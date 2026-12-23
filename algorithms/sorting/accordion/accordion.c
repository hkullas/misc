/*
 * Accordion Sort
 * Copyright (c) 2026 Heikki Kullas
 *
 * SPDX-License-Identifier: MIT
 */

/* ===== BUILD & TEST ================================================== */
/*
gcc -std=c17 -O3 -g -fstack-usage -shared -o accordion.dll accordion.c
gcc -std=c17 -O3 -g -shared -o introsort.dll introsort.c
gcc -std=c17 -O3 -g -DACCORDION_MEMORY_PROFILE -shared -o accordion_mem_prof.dll accordion.c memory_profile.c
py .\test.py
py .\test.py 10000 1000 3
*/

/* ===== INCLUDES ================================================== */

#include "accordion.h"

#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include "memory_profile.h"


/* ===== MACROS ================================================== */

// Lite Plus / Based on THE original Python implementation.
#define FORCE_LITE_PLUS false
#define LITE_PLUS_STARTING_CAPACITY 128U

// Standard
#define MAX_FOLDS 6U
#define MAX_HEAP_SIZE 256U
#define SAMPLE_SIZE 128U
#define GALLOP_THRESHOLD 6U
#define MIN_LEN 8U
#define ORDER_PERCENT 40U
#define STARTING_CAPACITY 32U

#define SINGLES_MAX_UNIQUE 8U
#define SINGLES_MIN_CHANGES 1U
#define SINGLES_MAX_CHANGES 40U

#define EXTEND_MIN_FOLDS 4U
#define EXTEND_MAX_FOLD_LENGTH 6U
#define EXTEND_RUN_LENGTH 64U

#define PAIRWISE_MAX_FOLDS 32U

// Lite
#define LITE_MAX_LIST_SIZE 256U
#define LITE_MAX_FOLDS 4U

#define LITE_EXTEND_MIN_FOLDS 1U
#define LITE_EXTEND_MAX_FOLD_LENGTH 6U
#define LITE_EXTEND_RUN_LENGTH 64U


/* ===== TYPEDEFS ================================================== */

// Represents a monotonic fold with dynamically managed or borrowed storage.
typedef struct fold {
    size_t length;
    size_t capacity;
    int last;
    int *values;
    bool borrowed;
} fold_t;

// Holds compressed folds and their shared storage.
typedef struct fold_list {
    fold_t *values;
    size_t length;
    size_t capacity;
    int *storage;
    size_t storage_length;
    size_t storage_capacity;
} fold_list_t;

// Represents a heap node used during k-way merging.
typedef struct heap_node {
    size_t fold;
    size_t index;
    int value;
} heap_node_t;

// Represents a monotonic fold using preallocated storage in the Lite version.
typedef struct lite_fold {
    size_t length;
    int last;
    int *values;
} lite_fold_t;

// Represents a Lite Plus fold with reusable, dynamically sized storage.
typedef struct lite_plus_fold {
    lite_fold_t fold;
    size_t capacity;
} lite_plus_fold_t;

// Defines the function signature for standard merge strategies.
typedef int (*merge_func_t)(fold_t *, fold_t *, fold_t *, bool);


/* ===== PRIVATE FUNCTION PROTOTYPES ================================================== */

// Lite Plus
static int accordion_sort_lite_plus(int *array, size_t length, bool reverse);
static int lite_plus_bellows_pull(int *array, size_t length, lite_plus_fold_t *accordion, size_t *accordion_count, lite_fold_t *compressed, size_t *compressed_count, size_t *compressed_offset, bool reverse, int *storage);
static void lite_plus_bellows_compress(int *array, lite_plus_fold_t *accordion, size_t *accordion_count, lite_fold_t *compressed, size_t *compressed_count, size_t *compressed_offset, bool reverse, int *storage);
static void lite_plus_bellows_finalize(int *array, lite_plus_fold_t *accordion, size_t accordion_count, lite_fold_t *compressed, size_t compressed_count, size_t compressed_offset, bool reverse, int *storage);
static size_t lite_plus_bellows_push(lite_fold_t *folds, size_t fold_count, int *target, bool reverse, int *storage);
static int lite_plus_fold_append(lite_plus_fold_t *fold, int value, size_t max_capacity);

// Standard Accordion
static int accordion_sort_standard(int *array, size_t length, bool reverse);
static int bellows_finalize(fold_t *accordion, size_t *count, fold_list_t *compressed, fold_t *result, bool reverse, bool ordered, merge_func_t merge_function, fold_t *working);
static void bellows_release(fold_t *accordion, fold_t *working, fold_list_t *compressed, fold_t *result);
static bool analyze_order(const int *array, bool *use_singles);

// Standard Bellows
static int bellows_pull_runs(const int *array, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working);
static bool should_extend_run(const fold_t *accordion, size_t count, size_t run_length);
static int bellows_pull_extended_run(const int *values, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working);
static int bellows_pull_run(const int *values, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working);
static int bellows_pull_singles(const int *array, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working);
static int bellows_push(fold_t *folds, size_t count, fold_t *result, bool reverse, merge_func_t merge_function);
static int bellows_compress(fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working);
static int bellows_merge_round(fold_t *source, fold_t *destination, size_t *count, bool reverse, merge_func_t merge_function);

// Standard Merging
static int merge_regular(fold_t *left, fold_t *right, fold_t *result, bool reverse);
static int merge_galloping(fold_t *left, fold_t *right, fold_t *result, bool reverse);
static int merge_two_folds(fold_t *left, fold_t *right, fold_t *result, bool reverse, bool galloping);
static void merge_regular_values(const fold_t *left, const fold_t *right, fold_t *result, size_t *left_index, size_t *right_index, bool reverse);
static void merge_galloping_values(const fold_t *left, const fold_t *right, fold_t *result, size_t *left_index, size_t *right_index, bool reverse);
static size_t gallop(const int *values, size_t start, size_t size, int target, bool inclusive, bool reverse);
static int merge_multiple_folds(fold_t *folds, size_t count, fold_t *result, bool reverse);
static int merge_pairwise(fold_t *folds, size_t count, fold_t *result, bool reverse);
static int merge_heap(fold_t *folds, size_t count, fold_t *result, bool reverse);
static void heap_sift_down(heap_node_t *heap, size_t count, size_t i, bool reverse);
static bool heap_before(heap_node_t a, heap_node_t b, bool reverse);

// Standard Fold Management
static int fold_reserve_exact(fold_t *fold, size_t capacity);
static int fold_append(fold_t *fold, const int *values, size_t count);
static int fold_append_single(fold_t *fold, int value);
static int fold_list_append(fold_list_t *list, fold_t *fold);
static int fold_list_reserve_storage(fold_list_t *list);
static void fold_normalize(fold_t *fold, bool reverse);
static void fold_clear(fold_t *fold);
static void fold_free(fold_t *fold);

// Lite Accordion
static int accordion_sort_lite(int *array, size_t length, bool reverse);

// Lite Bellows
static void lite_bellows_pull(const int *array, size_t length, size_t start, lite_fold_t *accordion, size_t *accordion_count, lite_fold_t *compressed, size_t *compressed_count, int *compressed_storage, size_t *compressed_offset, bool reverse);
static bool lite_should_extend_run(const lite_fold_t *accordion, size_t count, size_t run_length);
static void lite_bellows_compress(lite_fold_t *accordion, size_t *accordion_count, lite_fold_t *compressed, size_t *compressed_count, int *compressed_storage, size_t *compressed_offset, bool reverse);
static void lite_bellows_finalize(int *array, lite_fold_t *accordion, size_t accordion_count, lite_fold_t *compressed, size_t compressed_count, int *compressed_storage, size_t compressed_offset, bool reverse);
static void lite_bellows_push(lite_fold_t *folds, size_t fold_count, lite_fold_t *result, bool reverse, int *output);

// Lite Merging
static void lite_merge_two_folds(const lite_fold_t *left, const lite_fold_t *right, lite_fold_t *result, bool reverse);

// Lite Fold Management
static void lite_fold_append(lite_fold_t *fold, const int *values, size_t count);
static void lite_fold_normalize(lite_fold_t *fold, bool reverse);

// Shared Utilities
static bool matches(int value, int target, bool inclusive, bool reverse);
static size_t find_run_end(const int *array, size_t start, size_t length);
static void reverse_array(int *array, size_t length);
static void insertion_sort(int *array, size_t length, bool reverse);
static bool fold_accepts_run(int fold_first, int fold_last, int run_first, bool ascending, bool descending);


/* ===== PUBLIC FUNCTIONS ================================================== */

// Selects the appropriate Accordion version based on configuration and input length.
// Returns 0 on success or -1 on failure.
int accordion_sort(int *array, size_t length, bool reverse) {
    if (array == NULL) {
        return -1;
    }

    if (length <= 1) {
        return 0;
    }
    else if (FORCE_LITE_PLUS) {
        return accordion_sort_lite_plus(array, length, reverse);
    }
    else if (length <= LITE_MAX_LIST_SIZE) {
        return accordion_sort_lite(array, length, reverse);
    }

    return accordion_sort_standard(array, length, reverse);
}


/* ===== PRIVATE FUNCTIONS ================================================== */

// LITE PLUS / PYTHON ORIGINAL

// Sorts arrays using the original element-by-element Accordion algorithm.
// Returns 0 on success or -1 on allocation failure.
static int accordion_sort_lite_plus(int *array, size_t length, bool reverse) {
    if (length > SIZE_MAX / sizeof(int) / LITE_MAX_FOLDS) {
        return -1;
    }

    size_t compressed_capacity = (length - 1) / (2 * LITE_MAX_FOLDS) + 1;

    if (compressed_capacity > SIZE_MAX / sizeof(lite_fold_t)) {
        return -1;
    }

    lite_fold_t *compressed = MEM_MALLOC(compressed_capacity * sizeof(lite_fold_t));
    int *storage = MEM_MALLOC(length * sizeof(int));

    if (!compressed || !storage) {
        MEM_FREE(compressed);
        MEM_FREE(storage);
        return -1;
    }

    lite_plus_fold_t accordion[LITE_MAX_FOLDS] = {0};
    size_t accordion_count = 0;
    size_t compressed_count = 0;
    size_t compressed_offset = 0;

    int status = lite_plus_bellows_pull(array, length, accordion, &accordion_count, compressed, &compressed_count, &compressed_offset, reverse, storage);

    if (status == 0) {
        lite_plus_bellows_finalize(array, accordion, accordion_count, compressed, compressed_count, compressed_offset, reverse, storage);
    }

    for (size_t i = 0; i < LITE_MAX_FOLDS; i++) {
        MEM_FREE(accordion[i].fold.values);
    }

    MEM_FREE(compressed);
    MEM_FREE(storage);

    return status;
}

// Distributes individual elements into monotonic folds from oldest to newest.
// Compresses the active folds whenever a new fold would exceed the fold limit.
static int lite_plus_bellows_pull(int *array, size_t length, lite_plus_fold_t *accordion, size_t *accordion_count, lite_fold_t *compressed, size_t *compressed_count, size_t *compressed_offset, bool reverse, int *storage) {
    for (size_t i = 0; i < length; i++) {
        int value = array[i];
        bool appended = false;

        for (size_t j = 0; j < *accordion_count; j++) {
            lite_fold_t *fold = &accordion[j].fold;

            int first = fold->values[0];
            int last = fold->last;

            if (fold->length <= 1 || first == last || value == last || (first < last && value > last) || (first > last && value < last)) {
                if (lite_plus_fold_append(&accordion[j], value, length)) {
                    return -1;
                }

                appended = true;
                break;
            }
        }

        if (appended) {
            continue;
        }

        if (*accordion_count == LITE_MAX_FOLDS) {
            lite_plus_bellows_compress(array, accordion, accordion_count, compressed, compressed_count, compressed_offset, reverse, storage);
        }

        lite_plus_fold_t *fold = &accordion[*accordion_count];
        fold->fold.length = 0;

        if (lite_plus_fold_append(fold, value, length)) {
            return -1;
        }

        (*accordion_count)++;
    }

    return 0;
}

// Compresses the active folds into a single fold and resets the active fold count.
static void lite_plus_bellows_compress(int *array, lite_plus_fold_t *accordion, size_t *accordion_count, lite_fold_t *compressed, size_t *compressed_count, size_t *compressed_offset, bool reverse, int *storage) {
    lite_fold_t *fold = &compressed[*compressed_count];

    fold->values = array + *compressed_offset;

    lite_fold_t folds[LITE_MAX_FOLDS];

    for (size_t i = 0; i < *accordion_count; i++) {
        folds[i] = accordion[i].fold;
    }

    fold->length = lite_plus_bellows_push(folds, *accordion_count, fold->values, reverse, storage);

    *compressed_offset += fold->length;
    (*compressed_count)++;

    *accordion_count = 0;
}

// Merges the remaining active and compressed folds into the original array.
static void lite_plus_bellows_finalize(int *array, lite_plus_fold_t *accordion, size_t accordion_count, lite_fold_t *compressed, size_t compressed_count, size_t compressed_offset, bool reverse, int *storage) {
    if (compressed_count > 0) {
        lite_plus_bellows_compress(array, accordion, &accordion_count, compressed, &compressed_count, &compressed_offset, reverse, storage);
        (void)lite_plus_bellows_push(compressed, compressed_count, array, reverse, storage);
        return;
    }

    lite_fold_t folds[LITE_MAX_FOLDS];

    for (size_t i = 0; i < accordion_count; i++) {
        folds[i] = accordion[i].fold;
    }

    (void)lite_plus_bellows_push(folds, accordion_count, array, reverse, storage);
}

// Combines folds through successive pairwise merge rounds using reusable storage.
// Updates fold metadata in place and returns the total merged length.
static size_t lite_plus_bellows_push(lite_fold_t *folds, size_t fold_count, int *target, bool reverse, int *storage) {
    for (size_t i = 0; i < fold_count; i++) {
        lite_fold_normalize(&folds[i], reverse);
    }

    size_t current = 0;

    while (fold_count > 1) {
        size_t offset = 0;
        int *buffer = (current == 0 ? storage : target);

        for (size_t i = 0; i < fold_count - 1; i += 2) {
            lite_fold_t left = folds[i];
            lite_fold_t right = folds[i + 1];
            lite_fold_t *result_fold = &folds[i / 2];

            result_fold->values = buffer + offset;
            offset += left.length + right.length;

            lite_merge_two_folds(&left, &right, result_fold, reverse);
        }

        if (fold_count & 1) {
            lite_fold_t *src = &folds[fold_count - 1];
            lite_fold_t *dst = &folds[fold_count / 2];

            dst->length = src->length;
            dst->values = buffer + offset;

            memcpy(dst->values, src->values, src->length * sizeof(int));
        }

        fold_count = (fold_count + 1) / 2;
        current ^= 1U;
    }

    if (folds[0].values != target) {
        memcpy(target, folds[0].values, folds[0].length * sizeof(int));
    }

    return folds[0].length;
}

// Appends an element to a Lite Plus fold, growing its storage when necessary.
// Returns 0 on success or -1 on allocation failure.
static int lite_plus_fold_append(lite_plus_fold_t *fold, int value, size_t max_capacity) {
    if (fold->fold.length == fold->capacity) {
        if (fold->capacity > SIZE_MAX / sizeof(int) / 2) {
            return -1;
        }

        size_t capacity = (fold->capacity ? fold->capacity * 2 : LITE_PLUS_STARTING_CAPACITY);

        if (capacity > max_capacity) {
            capacity = max_capacity;
        }

        int *values = MEM_REALLOC(fold->fold.values, capacity * sizeof(int));

        if (!values) {
            return -1;
        }

        fold->fold.values = values;
        fold->capacity = capacity;
    }

    fold->fold.values[fold->fold.length] = value;
    fold->fold.length++;
    fold->fold.last = value;

    return 0;
}

// STANDARD ACCORDION

// Sorts the array using dynamically managed folds and adaptive merge strategies.
static int accordion_sort_standard(int *array, size_t length, bool reverse) {
    if (length > SIZE_MAX / sizeof(int)) {
        return -1;
    }

    size_t end = find_run_end(array, 0, length);

    if (end == length) {
        if (reverse ? (array[0] < array[length - 1]) : (array[0] > array[length - 1])) {
            reverse_array(array, length);
        }

        return 0;
    }

    fold_t accordion[MAX_FOLDS] = {0};
    fold_t working[MAX_FOLDS] = {0};
    fold_list_t compressed = {0};
    size_t count = 0;
    bool use_singles = false;
    bool ordered = analyze_order(array, &use_singles);
    merge_func_t merge_function = (ordered ? merge_galloping : merge_regular);

    fold_t result = {
        .capacity = length,
        .values = array,
        .borrowed = true
    };

    compressed.storage_capacity = length;

    int status;

    if (use_singles) {
        status = bellows_pull_singles(array, length, accordion, &count, &compressed, reverse, merge_function, working);
    }
    else {
        status = bellows_pull_runs(array, length, accordion, &count, &compressed, reverse, merge_function, working);
    }

    if (!status) {
        status = bellows_finalize(accordion, &count, &compressed, &result, reverse, ordered, merge_function, working);
    }

    bellows_release(accordion, working, &compressed, &result);

    return status;
}

// Combines the remaining folds using the merge strategy selected for the input.
static int bellows_finalize(fold_t *accordion, size_t *count, fold_list_t *compressed, fold_t *result, bool reverse, bool ordered, merge_func_t merge_function, fold_t *working) {
    if (compressed->length) {
        if (bellows_compress(accordion, count, compressed, reverse, merge_function, working)) {
            return -1;
        }

        if (ordered) {
            return bellows_push(compressed->values, compressed->length, result, reverse, merge_function);
        }

        return merge_multiple_folds(compressed->values, compressed->length, result, reverse);
    }

    return bellows_push(accordion, *count, result, reverse, merge_function);
}

// Releases all resources associated with the Standard accordion.
static void bellows_release(fold_t *accordion, fold_t *working, fold_list_t *compressed, fold_t *result) {
    for (size_t i = 0; i < MAX_FOLDS; i++) {
        fold_free(&accordion[i]);
        fold_free(&working[i]);
    }

    for (size_t i = 0; i < compressed->length; i++) {
        fold_free(&compressed->values[i]);
    }

    MEM_FREE(compressed->values);
    MEM_FREE(compressed->storage);
    fold_free(result);
}

// Analyzes a sample of the input to determine its ordering and select the appropriate pulling strategy.
static bool analyze_order(const int *array, bool *use_singles) {
    size_t changes = 0;
    int direction = 0;
    int unique_values[SINGLES_MAX_UNIQUE];
    size_t unique = 0;

    for (size_t i = 0; i < SAMPLE_SIZE; i++) {
        if (unique <= SINGLES_MAX_UNIQUE) {
            size_t j = 0;

            while (j < unique && unique_values[j] != array[i]) {
                j++;
            }

            if (j == unique) {
                if (unique < SINGLES_MAX_UNIQUE) {
                    unique_values[unique] = array[i];
                }

                unique++;
            }
        }

        if (i == 0) {
            continue;
        }

        int current = (array[i] > array[i - 1]) - (array[i] < array[i - 1]);

        if (!current) {
            continue;
        }

        if (direction && direction != current) {
            changes++;
        }

        direction = current;
    }

    *use_singles = unique <= SINGLES_MAX_UNIQUE || (changes >= SINGLES_MIN_CHANGES && changes <= SINGLES_MAX_CHANGES);

    return changes <= SAMPLE_SIZE * ORDER_PERCENT / 100;
}

// STANDARD BELLOWS

// Identifies monotonic runs and pulls them into the accordion.
// Extends short runs when the accordion contains enough small folds.
static int bellows_pull_runs(const int *array, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working) {
    for (size_t start = 0; start < length;) {
        size_t end = find_run_end(array, start, length);

        if (should_extend_run(accordion, *count, end - start)) {
            size_t remaining = length - start;
            size_t extended = (remaining < EXTEND_RUN_LENGTH ? remaining : EXTEND_RUN_LENGTH);

            if (bellows_pull_extended_run(array + start, extended, accordion, count, compressed, reverse, merge_function, working)) {
                return -1;
            }

            start += extended;
            continue;
        }

        if (bellows_pull_run(array + start, end - start, accordion, count, compressed, reverse, merge_function, working)) {
            return -1;
        }

        start = end;
    }

    return 0;
}

// Determines whether a short run should be extended based on the number of small folds in the accordion.
static bool should_extend_run(const fold_t *accordion, size_t count, size_t run_length) {
    if (count < EXTEND_MIN_FOLDS || run_length >= EXTEND_RUN_LENGTH) {
        return false;
    }

    size_t small_folds = 0;

    for (size_t i = 0; i < count; i++) {
        if (accordion[i].length <= EXTEND_MAX_FOLD_LENGTH) {
            small_folds++;
        }
    }

    return small_folds >= EXTEND_MIN_FOLDS;
}

// Sorts an extended run using insertion sort and pulls it into a new fold.
static int bellows_pull_extended_run(const int *values, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working) {
    int buffer[EXTEND_RUN_LENGTH];

    memcpy(buffer, values, length * sizeof(int));
    insertion_sort(buffer, length, reverse);

    if (*count == MAX_FOLDS && bellows_compress(accordion, count, compressed, reverse, merge_function, working)) {
        return -1;
    }

    fold_t *fold = &accordion[*count];
    (*count)++;

    return fold_append(fold, buffer, length);
}

// Appends a monotonic run to the first compatible fold or creates a new fold.
static int bellows_pull_run(const int *values, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working) {
    int first = values[0];
    int last = values[length - 1];
    bool ascending = first <= last;
    bool descending = first >= last;

    for (size_t i = 0; i < *count; i++) {
        fold_t *fold = &accordion[i];

        if (fold_accepts_run(fold->values[0], fold->last, first, ascending, descending)) {
            return fold_append(fold, values, length);
        }
    }

    if (*count == MAX_FOLDS && bellows_compress(accordion, count, compressed, reverse, merge_function, working)) {
        return -1;
    }

    fold_t *fold = &accordion[*count];
    (*count)++;

    return fold_append(fold, values, length);
}

// Pulls individual elements into the first compatible fold or creates a new fold.
static int bellows_pull_singles(const int *array, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working) {
    for (size_t i = 0; i < length; i++) {
        int value = array[i];
        bool appended = false;

        for (size_t j = 0; j < *count; j++) {
            fold_t *fold = &accordion[j];
            int first = fold->values[0];
            int last = fold->last;

            if (first == last || (first < last ? value >= last : value <= last)) {
                if (fold_append_single(fold, value)) {
                    return -1;
                }

                appended = true;
                break;
            }
        }

        if (!appended) {
            if (*count == MAX_FOLDS && bellows_compress(accordion, count, compressed, reverse, merge_function, working)) {
                return -1;
            }

            fold_t *fold = &accordion[*count];
            (*count)++;

            if (fold_append_single(fold, value)) {
                return -1;
            }
        }
    }

    return 0;
}

// Combines folds into a single fold using balanced pairwise merging.
static int bellows_push(fold_t *folds, size_t count, fold_t *result, bool reverse, merge_func_t merge_function) {
    if (count == 1) {
        fold_normalize(&folds[0], reverse);
    }

    while (count > 1) {
        if (count == 2) {
            return merge_function(&folds[0], &folds[1], result, reverse);
        }

        size_t out = 0;

        for (size_t i = 0; i + 1 < count; i += 2) {
            fold_t merged = {0};

            if (merge_function(&folds[i], &folds[i + 1], &merged, reverse)) {
                fold_free(&merged);
                return -1;
            }

            fold_free(&folds[i]);
            fold_free(&folds[i + 1]);

            folds[out] = merged;
            out++;
        }

        if (count & 1U) {
            folds[out] = folds[count - 1];
            out++;
            folds[count - 1] = (fold_t){0};
        }

        count = out;
    }

    return fold_append(result, folds[0].values, folds[0].length);
}

// Combines active folds into a single compressed fold and resets the accordion for reuse.
static int bellows_compress(fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working) {
    fold_t result = {0};
    size_t needed = 0;

    for (size_t i = 0; i < *count; i++) {
        needed += accordion[i].length;
    }

    if (needed > compressed->storage_capacity - compressed->storage_length) {
        return -1;
    }

    if (fold_list_reserve_storage(compressed)) {
        return -1;
    }

    result.values = compressed->storage + compressed->storage_length;
    result.capacity = needed;
    result.borrowed = true;

    fold_t *source = accordion;
    fold_t *destination = working;
    size_t remaining = *count;

    while (remaining > 2) {
        if (bellows_merge_round(source, destination, &remaining, reverse, merge_function)) {
            return -1;
        }

        fold_t *temp = source;
        source = destination;
        destination = temp;
    }

    if (remaining == 2) {
        if (merge_function(&source[0], &source[1], &result, reverse)) {
            goto cleanup;
        }
    }
    else if (remaining == 1) {
        fold_normalize(&source[0], reverse);

        if (fold_append(&result, source[0].values, source[0].length)) {
            goto cleanup;
        }
    }

    if (fold_list_append(compressed, &result)) {
        goto cleanup;
    }

    compressed->storage_length += needed;

    for (size_t i = 0; i < MAX_FOLDS; i++) {
        fold_clear(&accordion[i]);
        fold_clear(&working[i]);
    }

    *count = 0;

    return 0;

cleanup:
    fold_free(&result);
    return -1;
}

// Performs one pairwise merge round and carries over any unpaired fold.
static int bellows_merge_round(fold_t *source, fold_t *destination, size_t *count, bool reverse, merge_func_t merge_function) {
    size_t out = 0;

    for (size_t i = 0; i + 1 < *count; i += 2) {
        if (merge_function(&source[i], &source[i + 1], &destination[out], reverse)) {
            return -1;
        }

        out++;
    }

    if (*count & 1U) {
        fold_t *last = &source[*count - 1];

        fold_clear(&destination[out]);

        if (fold_append(&destination[out], last->values, last->length)) {
            return -1;
        }

        out++;
    }

    *count = out;

    return 0;
}

// STANDARD MERGING

// Combines two folds using regular two-way merging.
static int merge_regular(fold_t *left, fold_t *right, fold_t *result, bool reverse) {
    return merge_two_folds(left, right, result, reverse, false);
}

// Combines two folds using galloping merge when both folds are sufficiently large.
static int merge_galloping(fold_t *left, fold_t *right, fold_t *result, bool reverse) {
    if (left->length < MIN_LEN || right->length < MIN_LEN) {
        return merge_two_folds(left, right, result, reverse, false);
    }

    return merge_two_folds(left, right, result, reverse, true);
}

// Prepares two folds for merging and combines them using the selected merge strategy.
static int merge_two_folds(fold_t *left, fold_t *right, fold_t *result, bool reverse, bool galloping) {
    size_t capacity = left->length + right->length;

    if (fold_reserve_exact(result, capacity)) {
        return -1;
    }

    fold_clear(result);

    fold_normalize(left, reverse);
    fold_normalize(right, reverse);

    if (matches(left->last, right->values[0], true, reverse)) {
        return (fold_append(result, left->values, left->length) || fold_append(result, right->values, right->length) ? -1 : 0);
    }
    else if (matches(right->last, left->values[0], true, reverse)) {
        return (fold_append(result, right->values, right->length) || fold_append(result, left->values, left->length) ? -1 : 0);
    }

    size_t left_index = 0;
    size_t right_index = 0;

    if (galloping) {
        merge_galloping_values(left, right, result, &left_index, &right_index, reverse);
    }
    else {
        merge_regular_values(left, right, result, &left_index, &right_index, reverse);
    }

    return (fold_append(result, left->values + left_index, left->length - left_index) || fold_append(result, right->values + right_index, right->length - right_index) ? -1 : 0);
}

// Merges elements from two normalized folds until either fold is exhausted.
static void merge_regular_values(const fold_t *left, const fold_t *right, fold_t *result, size_t *left_index, size_t *right_index, bool reverse) {
    while (*left_index < left->length && *right_index < right->length) {
        if (matches(left->values[*left_index], right->values[*right_index], true, reverse)) {
            result->values[result->length] = left->values[*left_index];
            (*left_index)++;
        }
        else {
            result->values[result->length] = right->values[*right_index];
            (*right_index)++;
        }

        result->length++;
    }
}

// Merges two normalized folds and uses galloping search after consecutive matches.
static void merge_galloping_values(const fold_t *left, const fold_t *right, fold_t *result, size_t *left_index, size_t *right_index, bool reverse) {
    size_t left_streak = 0;
    size_t right_streak = 0;

    while (*left_index < left->length && *right_index < right->length) {
        if (matches(left->values[*left_index], right->values[*right_index], true, reverse)) {
            result->values[result->length] = left->values[*left_index];
            result->length++;
            (*left_index)++;

            left_streak++;
            right_streak = 0;

            if (left_streak >= GALLOP_THRESHOLD && *left_index < left->length) {
                size_t end = gallop(left->values, *left_index, left->length, right->values[*right_index], true, reverse);

                memcpy(result->values + result->length, left->values + *left_index, (end - *left_index) * sizeof(int));
                result->length += end - *left_index;

                *left_index = end;
                left_streak = 0;
            }
        }
        else {
            result->values[result->length] = right->values[*right_index];
            result->length++;
            (*right_index)++;

            right_streak++;
            left_streak = 0;

            if (right_streak >= GALLOP_THRESHOLD && *right_index < right->length) {
                size_t end = gallop(right->values, *right_index, right->length, left->values[*left_index], false, reverse);

                memcpy(result->values + result->length, right->values + *right_index, (end - *right_index) * sizeof(int));
                result->length += end - *right_index;

                *right_index = end;
                right_streak = 0;
            }
        }
    }
}

// Finds the end of a matching range using exponential search followed by binary search.
static size_t gallop(const int *values, size_t start, size_t size, int target, bool inclusive, bool reverse) {
    size_t step = 1;
    size_t remaining = size - start;

    while (step <= remaining && matches(values[start + step - 1], target, inclusive, reverse)) {
        if (step > remaining / 2) {
            step = remaining + 1;
            break;
        }

        step *= 2;
    }

    size_t low = start + step / 2;
    size_t high = start + (step < remaining ? step : remaining);

    while (low < high) {
        size_t mid = low + (high - low) / 2;

        if (matches(values[mid], target, inclusive, reverse)) {
            low = mid + 1;
        }
        else {
            high = mid;
        }
    }

    return low;
}

// Combines multiple folds using pairwise or heap-based merging depending on the fold count.
static int merge_multiple_folds(fold_t *folds, size_t count, fold_t *result, bool reverse) {
    if (count <= PAIRWISE_MAX_FOLDS) {
        return merge_pairwise(folds, count, result, reverse);
    }

    while (true) {
        if (count <= MAX_HEAP_SIZE) {
            return merge_heap(folds, count, result, reverse);
        }

        size_t out = 0;

        for (size_t i = 0; i < count;) {
            size_t group = (count - i < MAX_HEAP_SIZE ? count - i : MAX_HEAP_SIZE);

            if (group == 1) {
                folds[out] = folds[i];
                folds[i] = (fold_t){0};
            }
            else {
                fold_t merged = {0};

                if (merge_heap(folds + i, group, &merged, reverse)) {
                    fold_free(&merged);
                    return -1;
                }

                for (size_t j = 0; j < group; j++) {
                    fold_free(&folds[i + j]);
                }

                folds[out] = merged;
            }

            out++;
            i += group;
        }

        count = out;
    }
}

// Combines folds using balanced pairwise merging and two reusable buffers.
static int merge_pairwise(fold_t *folds, size_t count, fold_t *result, bool reverse) {
    if (count <= 2) {
        return bellows_push(folds, count, result, reverse, merge_regular);
    }

    size_t capacity = 0;

    for (size_t i = 0; i < count; i++) {
        capacity += folds[i].length;
    }

    int *buffers[2] = {
        MEM_MALLOC(capacity * sizeof(int)),
        MEM_MALLOC(capacity * sizeof(int))
    };

    int status = -1;

    if (!buffers[0] || !buffers[1]) {
        goto cleanup;
    }

    size_t current = 0;

    while (count > 2) {
        size_t out = 0;
        size_t offset = 0;

        for (size_t i = 0; i < count; i += 2) {
            size_t needed = folds[i].length;

            if (i + 1 < count) {
                needed += folds[i + 1].length;
            }

            fold_t merged = {
                .capacity = needed,
                .values = buffers[current] + offset,
                .borrowed = true
            };

            if (i + 1 < count) {
                if (merge_regular(&folds[i], &folds[i + 1], &merged, reverse)) {
                    goto cleanup;
                }

                fold_free(&folds[i + 1]);
            }
            else {
                if (fold_append(&merged, folds[i].values, folds[i].length)) {
                    goto cleanup;
                }
            }

            fold_free(&folds[i]);

            folds[out] = merged;
            out++;
            offset += needed;
        }

        count = out;
        current ^= 1U;
    }

    status = merge_regular(&folds[0], &folds[1], result, reverse);

cleanup:
    MEM_FREE(buffers[0]);
    MEM_FREE(buffers[1]);

    return status;
}

// Combines multiple normalized folds using a heap-based k-way merge.
static int merge_heap(fold_t *folds, size_t count, fold_t *result, bool reverse) {
    size_t capacity = 0;

    for (size_t i = 0; i < count; i++) {
        capacity += folds[i].length;
    }

    if (capacity > result->capacity) {
        if (result->borrowed) {
            return -1;
        }

        result->values = MEM_MALLOC(capacity * sizeof(int));

        if (!result->values) {
            return -1;
        }

        result->capacity = capacity;
    }

    fold_clear(result);

    heap_node_t heap[MAX_HEAP_SIZE];

    for (size_t i = 0; i < count; i++) {
        fold_normalize(&folds[i], reverse);
        heap[i] = (heap_node_t){i, 0, folds[i].values[0]};
    }

    for (size_t i = count / 2; i > 0; i--) {
        heap_sift_down(heap, count, i - 1, reverse);
    }

    while (count) {
        heap_node_t node = heap[0];

        result->values[result->length] = node.value;
        result->length++;
        node.index++;

        if (node.index == folds[node.fold].length) {
            count--;
            heap[0] = heap[count];
        }
        else {
            node.value = folds[node.fold].values[node.index];
            heap[0] = node;
        }

        heap_sift_down(heap, count, 0, reverse);
    }

    result->last = result->values[result->length - 1];

    return 0;
}

// Restores the heap property by moving a node down to its correct position.
static void heap_sift_down(heap_node_t *heap, size_t count, size_t i, bool reverse) {
    if (i >= count) {
        return;
    }

    heap_node_t node = heap[i];

    while (i < count / 2) {
        size_t child = i * 2 + 1;

        if (child + 1 < count && heap_before(heap[child + 1], heap[child], reverse)) {
            child++;
        }

        if (!heap_before(heap[child], node, reverse)) {
            break;
        }

        heap[i] = heap[child];
        i = child;
    }

    heap[i] = node;
}

// Determines heap priority based on the requested sort order, using the fold index to break ties.
static bool heap_before(heap_node_t a, heap_node_t b, bool reverse) {
    if (a.value == b.value) {
        return a.fold < b.fold;
    }

    return (reverse ? a.value > b.value : a.value < b.value);
}

// STANDARD FOLD MANAGEMENT

// Ensures that a fold has at least the requested capacity without geometric growth.
static int fold_reserve_exact(fold_t *fold, size_t capacity) {
    if (capacity > fold->capacity) {
        if (fold->borrowed) {
            return -1;
        }

        int *p = (fold->values ? MEM_REALLOC(fold->values, capacity * sizeof(int)) : MEM_MALLOC(capacity * sizeof(int)));

        if (!p) {
            return -1;
        }

        fold->values = p;
        fold->capacity = capacity;
    }

    return 0;
}

// Appends elements to a fold, growing its owned storage geometrically when necessary.
static int fold_append(fold_t *fold, const int *values, size_t count) {
    if (!count) {
        return 0;
    }
    else if (count > SIZE_MAX / sizeof(int) - fold->length) {
        return -1;
    }

    size_t needed = fold->length + count;

    if (needed > fold->capacity) {
        if (fold->borrowed) {
            return -1;
        }

        size_t capacity = (fold->capacity ? fold->capacity : STARTING_CAPACITY);

        while (capacity < needed) {
            if (capacity > SIZE_MAX / sizeof(int) / 2) {
                capacity = needed;
                break;
            }

            capacity *= 2;
        }

        int *p = MEM_REALLOC(fold->values, capacity * sizeof(int));

        if (!p) {
            return -1;
        }

        fold->values = p;
        fold->capacity = capacity;
    }

    memcpy(fold->values + fold->length, values, count * sizeof(int));

    fold->length = needed;
    fold->last = fold->values[needed - 1];

    return 0;
}

// Appends a single element to a fold, delegating to fold_append when additional capacity is needed.
static int fold_append_single(fold_t *fold, int value) {
    if (fold->length == fold->capacity) {
        return fold_append(fold, &value, 1);
    }

    fold->values[fold->length] = value;
    fold->length++;
    fold->last = value;

    return 0;
}

// Transfers a fold into the fold list, growing the list when necessary and clearing the source descriptor.
static int fold_list_append(fold_list_t *list, fold_t *fold) {
    if (list->length == list->capacity) {
        if (list->capacity > SIZE_MAX / sizeof(fold_t) / 2) {
            return -1;
        }

        size_t capacity = (list->capacity ? list->capacity * 2 : 8);

        fold_t *p = MEM_REALLOC(list->values, capacity * sizeof(fold_t));

        if (!p) {
            return -1;
        }

        list->values = p;
        list->capacity = capacity;
    }

    list->values[list->length] = *fold;
    list->length++;

    *fold = (fold_t){0};

    return 0;
}

// Allocates the backing storage for compressed folds if it has not already been allocated.
static int fold_list_reserve_storage(fold_list_t *list) {
    if (!list->storage) {
        list->storage = MEM_MALLOC(list->storage_capacity * sizeof(int));

        if (!list->storage) {
            return -1;
        }
    }

    return 0;
}

// Ensures that a fold follows the requested sort order by reversing its elements when necessary.
static void fold_normalize(fold_t *fold, bool reverse) {
    if (!fold->length) {
        return;
    }

    if (reverse ? fold->values[0] < fold->last : fold->values[0] > fold->last) {
        reverse_array(fold->values, fold->length);
        fold->last = fold->values[fold->length - 1];
    }
}

// Resets the fold's length and last value while retaining its allocated storage.
static void fold_clear(fold_t *fold) {
    fold->length = 0;
    fold->last = 0;
}

// Releases owned storage and resets the fold descriptor.
static void fold_free(fold_t *fold) {
    if (!fold->borrowed) {
        MEM_FREE(fold->values);
    }

    *fold = (fold_t){0};
}

// LITE ACCORDION

// Sorts small arrays using stack-allocated folds without dynamic memory allocation.
static int accordion_sort_lite(int *array, size_t length, bool reverse) {
    size_t end = find_run_end(array, 0, length);

    if (end == length) {
        if (reverse ? array[0] < array[length - 1] : array[0] > array[length - 1]) {
            reverse_array(array, length);
        }

        return 0;
    }

    int accordion_storage[LITE_MAX_FOLDS][LITE_MAX_LIST_SIZE];
    lite_fold_t accordion[LITE_MAX_FOLDS];
    size_t accordion_count = 1;

    for (size_t i = 0; i < LITE_MAX_FOLDS; i++) {
        accordion[i].values = accordion_storage[i];
    }

    int compressed_storage[LITE_MAX_LIST_SIZE];
    lite_fold_t compressed[(LITE_MAX_LIST_SIZE + LITE_MAX_FOLDS - 1) / LITE_MAX_FOLDS];
    size_t compressed_count = 0;
    size_t compressed_offset = 0;

    memcpy(accordion[0].values, array, end * sizeof(int));
    accordion[0].length = end;
    accordion[0].last = array[end - 1];

    lite_bellows_pull(array, length, end, accordion, &accordion_count, compressed, &compressed_count, compressed_storage, &compressed_offset, reverse);

    lite_bellows_finalize(array, accordion, accordion_count, compressed, compressed_count, compressed_storage, compressed_offset, reverse);

    return 0;
}

// LITE BELLOWS

// Detects monotonic runs and distributes them into stack-allocated folds, compressing when necessary.
static void lite_bellows_pull(const int *array, size_t length, size_t start, lite_fold_t *accordion, size_t *accordion_count, lite_fold_t *compressed, size_t *compressed_count, int *compressed_storage, size_t *compressed_offset, bool reverse) {
    while (start < length) {
        size_t end = find_run_end(array, start, length);
        size_t run_length = end - start;

        if (lite_should_extend_run(accordion, *accordion_count, run_length)) {
            size_t remaining = length - start;
            size_t extended = (remaining < LITE_EXTEND_RUN_LENGTH ? remaining : LITE_EXTEND_RUN_LENGTH);

            if (*accordion_count == LITE_MAX_FOLDS) {
                lite_bellows_compress(accordion, accordion_count, compressed, compressed_count, compressed_storage, compressed_offset, reverse);
            }

            lite_fold_t *fold = &accordion[*accordion_count];
            (*accordion_count)++;

            memcpy(fold->values, array + start, extended * sizeof(int));
            insertion_sort(fold->values, extended, reverse);

            fold->length = extended;
            fold->last = fold->values[extended - 1];

            start += extended;
            continue;
        }

        int first = array[start];
        int last = array[end - 1];

        bool ascending = first <= last;
        bool descending = first >= last;
        bool appended = false;

        for (size_t i = 0; i < *accordion_count; i++) {
            lite_fold_t *fold = &accordion[i];

            if (fold_accepts_run(fold->values[0], fold->last, first, ascending, descending)) {
                lite_fold_append(fold, array + start, run_length);
                appended = true;
                break;
            }
        }

        if (!appended) {
            if (*accordion_count == LITE_MAX_FOLDS) {
                lite_bellows_compress(accordion, accordion_count, compressed, compressed_count, compressed_storage, compressed_offset, reverse);
            }

            lite_fold_t *fold = &accordion[*accordion_count];
            (*accordion_count)++;

            fold->length = 0;
            lite_fold_append(fold, array + start, run_length);
        }

        start = end;
    }
}

// Determines whether a short run should be extended based on the number of small active folds.
static bool lite_should_extend_run(const lite_fold_t *accordion, size_t count, size_t run_length) {
    if (run_length >= LITE_EXTEND_RUN_LENGTH) {
        return false;
    }

    size_t small_folds = 0;

    for (size_t i = 0; i < count; i++) {
        if (accordion[i].length <= LITE_EXTEND_MAX_FOLD_LENGTH) {
            small_folds++;
        }
    }

    return small_folds >= LITE_EXTEND_MIN_FOLDS;
}

// Compresses the active folds into a single fold and resets the active fold count.
static void lite_bellows_compress(lite_fold_t *accordion, size_t *accordion_count, lite_fold_t *compressed, size_t *compressed_count, int *compressed_storage, size_t *compressed_offset, bool reverse) {
    lite_fold_t *fold = &compressed[*compressed_count];

    fold->values = compressed_storage + *compressed_offset;

    lite_bellows_push(accordion, *accordion_count, fold, reverse, NULL);

    *compressed_offset += fold->length;
    (*compressed_count)++;

    *accordion_count = 0;
}

// Merges the remaining active and compressed folds into the original array.
static void lite_bellows_finalize(int *array, lite_fold_t *accordion, size_t accordion_count, lite_fold_t *compressed, size_t compressed_count, int *compressed_storage, size_t compressed_offset, bool reverse) {
    if (compressed_count > 0) {
        lite_bellows_compress(accordion, &accordion_count, compressed, &compressed_count, compressed_storage, &compressed_offset, reverse);

        lite_bellows_push(compressed, compressed_count, NULL, reverse, array);
    }
    else {
        lite_bellows_push(accordion, accordion_count, NULL, reverse, array);
    }
}

// Combines Lite folds through successive pairwise merge rounds using stack-allocated buffers.
static void lite_bellows_push(lite_fold_t *folds, size_t fold_count, lite_fold_t *result, bool reverse, int *output) {
    for (size_t i = 0; i < fold_count; i++) {
        lite_fold_normalize(&folds[i], reverse);
    }

    int storage[2][LITE_MAX_LIST_SIZE];
    size_t capacity = (fold_count + 1) / 2;
    lite_fold_t merged[2][capacity];

    size_t current = 0;

    lite_fold_t *source = folds;
    lite_fold_t *destination = merged[current];

    while (fold_count > 1) {
        size_t offset = 0;

        for (size_t i = 0; i < fold_count - 1; i += 2) {
            lite_fold_t *left = &source[i];
            lite_fold_t *right = &source[i + 1];
            lite_fold_t *result_fold = &destination[i / 2];

            result_fold->values = storage[current] + offset;
            offset += left->length + right->length;

            lite_merge_two_folds(left, right, result_fold, reverse);
        }

        if (fold_count & 1) {
            lite_fold_t *src = &source[fold_count - 1];
            lite_fold_t *dst = &destination[fold_count / 2];

            dst->length = src->length;
            dst->values = storage[current] + offset;

            memcpy(dst->values, src->values, src->length * sizeof(int));
        }

        fold_count = (fold_count + 1) / 2;

        source = destination;
        current ^= 1U;
        destination = merged[current];
    }

    if (output != NULL) {
        memcpy(output, source[0].values, source[0].length * sizeof(int));
    }
    else {
        result->length = source[0].length;
        memcpy(result->values, source[0].values, result->length * sizeof(int));
    }
}

// LITE MERGING

// Merges two normalized Lite folds, using direct concatenation when their ranges do not overlap.
static void lite_merge_two_folds(const lite_fold_t *left, const lite_fold_t *right, lite_fold_t *result, bool reverse) {
    if (reverse ? left->values[left->length - 1] >= right->values[0] : left->values[left->length - 1] <= right->values[0]) {
        memcpy(result->values, left->values, left->length * sizeof(int));
        memcpy(result->values + left->length, right->values, right->length * sizeof(int));

        result->length = left->length + right->length;
        return;
    }
    else if (reverse ? right->values[right->length - 1] >= left->values[0] : right->values[right->length - 1] <= left->values[0]) {
        memcpy(result->values, right->values, right->length * sizeof(int));
        memcpy(result->values + right->length, left->values, left->length * sizeof(int));

        result->length = right->length + left->length;
        return;
    }

    size_t result_index = 0;
    size_t left_index = 0;
    size_t right_index = 0;

    int left_value = left->values[0];
    int right_value = right->values[0];

    while (true) {
        if (reverse ? left_value >= right_value : left_value <= right_value) {
            result->values[result_index] = left_value;
            result_index++;
            left_index++;

            if (left_index == left->length) {
                break;
            }

            left_value = left->values[left_index];
        }
        else {
            result->values[result_index] = right_value;
            result_index++;
            right_index++;

            if (right_index == right->length) {
                break;
            }

            right_value = right->values[right_index];
        }
    }

    if (left_index < left->length) {
        memcpy(result->values + result_index, left->values + left_index, (left->length - left_index) * sizeof(int));
    }
    else {
        memcpy(result->values + result_index, right->values + right_index, (right->length - right_index) * sizeof(int));
    }

    result->length = left->length + right->length;
}

// LITE FOLD MANAGEMENT

// Appends elements to a Lite fold using its preallocated storage.
static void lite_fold_append(lite_fold_t *fold, const int *values, size_t count) {
    memcpy(fold->values + fold->length, values, count * sizeof(int));

    fold->length += count;
    fold->last = values[count - 1];
}

// Ensures that a Lite fold follows the requested sort order by reversing its elements when necessary.
static void lite_fold_normalize(lite_fold_t *fold, bool reverse) {
    int first = fold->values[0];
    int last = fold->values[fold->length - 1];

    if (reverse ? first < last : first > last) {
        reverse_array(fold->values, fold->length);
    }
}

// SHARED UTILITIES

// Compares two values according to the requested sort order and comparison inclusivity.
static bool matches(int value, int target, bool inclusive, bool reverse) {
    if (reverse) {
        return (inclusive ? value >= target : value > target);
    }

    return (inclusive ? value <= target : value < target);
}

// Detects a monotonic run starting at the given index and returns its exclusive end index.
static size_t find_run_end(const int *array, size_t start, size_t length) {
    size_t end = start + 1;
    int first = array[start];

    while (end < length && array[end] == first) {
        end++;
    }

    if (end < length) {
        bool ascending = array[end] > first;
        end++;

        if (ascending) {
            while (end < length && array[end] >= array[end - 1]) {
                end++;
            }
        }
        else {
            while (end < length && array[end] <= array[end - 1]) {
                end++;
            }
        }
    }

    return end;
}

// Reverses the order of elements in an array in place.
static void reverse_array(int *array, size_t length) {
    for (size_t i = 0; i < length / 2; i++) {
        int temp = array[i];
        array[i] = array[length - 1 - i];
        array[length - 1 - i] = temp;
    }
}

// Sorts an array in place using insertion sort in the requested sort order.
static void insertion_sort(int *array, size_t length, bool reverse) {
    for (size_t i = 1; i < length; i++) {
        int value = array[i];
        size_t j = i;

        while (j > 0 && matches(value, array[j - 1], false, reverse)) {
            array[j] = array[j - 1];
            j--;
        }

        array[j] = value;
    }
}

// Determines whether a run can be appended to a fold while preserving its monotonic order.
static bool fold_accepts_run(int fold_first, int fold_last, int run_first, bool ascending, bool descending) {
    return (ascending & (fold_last <= run_first) & (fold_first <= fold_last)) | (descending & (fold_last >= run_first) & (fold_first >= fold_last));
}
