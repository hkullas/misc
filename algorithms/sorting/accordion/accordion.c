/*
 * Accordion Sort
 * Copyright (c) 2026 Heikki Kullas
 *
 * SPDX-License-Identifier: MIT
 */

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

#define LITE_MAX_LIST_SIZE 256U
#define LITE_MAX_FOLDS 4U

#define LITE_EXTEND_MIN_FOLDS 1U
#define LITE_EXTEND_MAX_FOLD_LENGTH 6U
#define LITE_EXTEND_RUN_LENGTH 64U


/* ===== TYPEDEFS ================================================== */

// A single fold in an accordion.
typedef struct fold {
    size_t length; // Elements count
    size_t capacity; // How many elements it can hold
    int last; // Last element in cache
    int *values; // Pointer to the elements it holds
    bool borrowed; // Own allocated buffer
} fold_t;

// A collection of folds after each full bellows pull.
typedef struct fold_list {
    fold_t *values; // Pointer to the folds it holds
    size_t length; // Folds count
    size_t capacity; // How many folds it can hold
    int *storage;
    size_t storage_length;
    size_t storage_capacity;
} fold_list_t;

// One node in heap used in k-way merge
typedef struct heap_node {
    size_t fold; // Fold id
    size_t index; // Element in that fold
    int value; // Cached value
} heap_node_t;

// Same as fold_t, but for Lite version with fixed size.
typedef struct lite_fold {
    size_t length;
    int last;
    int *values;
} lite_fold_t;

typedef int (*merge_func_t)(fold_t *, fold_t *, fold_t *, bool);


/* ===== FUNCTION PROTOTYPES ================================================== */

static int standard_accordion_sort(int *array, size_t length, bool reverse);
static int lite_accordion_sort(int *array, size_t length, bool reverse);

static int bellows_pull_singles(const int *array, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working);
static int bellows_pull_runs(const int *array, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working);
static int bellows_push(fold_t *folds, size_t count, fold_t *result, bool reverse, merge_func_t merge_function);

static int fold_append_single(fold_t *fold, int value);
static int fold_append(fold_t *fold, const int *values, size_t count);
static int fold_into_collection(fold_list_t *list, fold_t *fold);

static int compress(fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working);

static int merge(fold_t *left, fold_t *right, fold_t *result, bool reverse, bool galloping);
static int merge_galloping(fold_t *left, fold_t *right, fold_t *result, bool reverse);
static size_t gallop(const int *values, size_t start, size_t size, int target, bool inclusive, bool reverse);
static int merge_regular(fold_t *left, fold_t *right, fold_t *result, bool reverse);
static int k_way_merge(fold_t *folds, size_t count, fold_t *result, bool reverse);
static int pairwise_merge(fold_t *folds, size_t count, fold_t *result, bool reverse);
static int heap_merge(fold_t *folds, size_t count, fold_t *result, bool reverse);
static void heap_down(heap_node_t *heap, size_t count, size_t i, bool reverse);
static bool heap_before(heap_node_t a, heap_node_t b, bool reverse);

static bool detect_order(const int *array, bool *use_singles);
static void normalize(fold_t *fold, bool reverse);
static bool matches(int value, int target, bool inclusive, bool reverse);
static void fold_clear(fold_t *fold);
static void fold_free(fold_t *fold);

static void lite_merge_folds(lite_fold_t *folds, size_t fold_count, lite_fold_t *result, bool reverse, int *output);


/* ===== MAIN FUNCTIONS ================================================== */

int accordion_sort(int *array, size_t length, bool reverse) {
    if (array == NULL) {
        return -1;
    }

    if (length <= 1) {
        return 0;
    }
    else if (length <= LITE_MAX_LIST_SIZE) {
        return lite_accordion_sort(array, length, reverse);
    }

    return standard_accordion_sort(array, length, reverse);
}

// Main function for the standard version of accordion sort.
static int standard_accordion_sort(int *array, size_t length, bool reverse) {
    if (!array || length > SIZE_MAX / sizeof(int)) {
        return -1;
    }
    else if (length <= 1) {
        return 0;
    }
    else if (length < SAMPLE_SIZE) {
        return -1;
    }

    size_t end = 1;

    while (end < length && array[end] == array[0]) {
        end++;
    }

    if (end == length) {
        return 0;
    }

    bool ascending = array[end] > array[0];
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

    if (end == length) {
        if (ascending == reverse) {
            for (size_t i = 0; i < length / 2; i++) {
                int temp = array[i];
                array[i] = array[length - 1 - i];
                array[length - 1 - i] = temp;
            }
        }

        return 0;
    }

    fold_t accordion[MAX_FOLDS] = {0};
    size_t count = 0;
    fold_list_t compressed = {0};
    bool use_singles = false;
    bool ordered = detect_order(array, &use_singles);
    merge_func_t merge_function;
    int status;
    fold_t working[MAX_FOLDS] = {0};

    fold_t result = {
        .capacity = length,
        .values = array,
        .borrowed = true
    };

    compressed.storage_capacity = length;
    merge_function = ordered ? merge_galloping : merge_regular;

    if (use_singles) {
        status = bellows_pull_singles(array, length, accordion, &count, &compressed, reverse, merge_function, working);
    } else {
        status = bellows_pull_runs(array, length, accordion, &count, &compressed, reverse, merge_function, working);
    }

    if (status) {
        goto cleanup;
    }

    if (compressed.length) {
        if (compress(accordion, &count, &compressed, reverse, merge_function, working)) {
            status = -1;
            goto cleanup;
        }

        if (ordered) {
            status = bellows_push(compressed.values, compressed.length, &result, reverse, merge_function);
        } else {
            status = k_way_merge(compressed.values, compressed.length, &result, reverse);
        }
    }
    else {
        status = bellows_push(accordion, count, &result, reverse, merge_function);
    }

cleanup:
    for (size_t i = 0; i < MAX_FOLDS; i++) {
        fold_free(&accordion[i]);
        fold_free(&working[i]);
    }

    for (size_t i = 0; i < compressed.length; i++) {
        fold_free(&compressed.values[i]);
    }

    MEM_FREE(compressed.values);
    MEM_FREE(compressed.storage);
    fold_free(&result);

    return status;
}

static int lite_accordion_sort(int *array, size_t length, bool reverse) {
    int first = array[0];
    size_t end = 1;

    while (end < length && array[end] == first) {
        end++;
    }

    if (end < length) {
        if (array[end] > first) {
            end++;
            while (end < length && array[end] >= array[end - 1]) {
                end++;
            }
        }
        else {
            end++;
            while (end < length && array[end] <= array[end - 1]) {
                end ++;
            }
        }
    }

    if (end == length) {
        if (reverse ? (first < array[length - 1]) : (first > array[length - 1])) {
            for (size_t i = 0; i < length / 2; i++) {
                int temp = array[i];
                array[i] = array[length - 1 - i];
                array[length - 1 - i] = temp;
            }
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

    for (size_t start = end; start < length;) {
        size_t stop = start + 1;
        int first = array[start];

        while (stop < length && array[stop] == first) {
            stop++;
        }

        if (stop < length) {
            bool ascending = array[stop++] > first;

            if (ascending) {
                while (stop < length && array[stop] >= array[stop - 1]) {
                    stop++;
                }
            }
            else {
                while (stop < length && array[stop] <= array[stop - 1]) {
                    stop++;
                }
            }
        }

        if (accordion_count >= LITE_EXTEND_MIN_FOLDS &&
            stop - start < LITE_EXTEND_RUN_LENGTH) {

            size_t small_folds = 0;

            for (size_t j = 0; j < accordion_count; j++) {
                if (accordion[j].length <= LITE_EXTEND_MAX_FOLD_LENGTH) {
                    small_folds++;
                }
            }

            if (small_folds >= LITE_EXTEND_MIN_FOLDS) {
                size_t remaining = length - start;
                size_t extended = remaining < LITE_EXTEND_RUN_LENGTH
                    ? remaining : LITE_EXTEND_RUN_LENGTH;

                if (accordion_count == LITE_MAX_FOLDS) {
                    compressed[compressed_count].values =
                        compressed_storage + compressed_offset;

                    lite_merge_folds(accordion, accordion_count,
                                     &compressed[compressed_count], reverse, NULL);

                    compressed_offset += compressed[compressed_count].length;
                    compressed_count++;
                    accordion_count = 0;
                }

                lite_fold_t *fold = &accordion[accordion_count++];

                memcpy(fold->values, array + start, extended * sizeof(int));

                for (size_t j = 1; j < extended; j++) {
                    int value = fold->values[j];
                    size_t k = j;

                    while (k > 0 && matches(value, fold->values[k - 1], false, reverse)) {
                        fold->values[k] = fold->values[k - 1];
                        k--;
                    }

                    fold->values[k] = value;
                }

                fold->length = extended;
                fold->last = fold->values[extended - 1];

                start += extended;
                continue;
            }
        }

        int last = array[stop - 1];
        size_t run_length = stop - start;
        bool ascending = first <= last;
        bool descending = first >= last;
        bool appended = false;

        for (size_t j = 0; j < accordion_count; j++) {
            lite_fold_t *fold = &accordion[j];
            int fold_first = fold->values[0];
            int fold_last = fold->last;

            if ((ascending & (fold_last <= first) & (fold_first <= fold_last)) |
                (descending & (fold_last >= first) & (fold_first >= fold_last))) {
                memcpy(fold->values + fold->length,
                       array + start, run_length * sizeof(int));

                fold->length += run_length;
                fold->last = last;
                appended = true;
                break;
            }
        }

        if (!appended) {
            if (accordion_count == LITE_MAX_FOLDS) {
                compressed[compressed_count].values =
                    compressed_storage + compressed_offset;

                lite_merge_folds(accordion, accordion_count,
                                 &compressed[compressed_count], reverse, NULL);

                compressed_offset += compressed[compressed_count].length;
                compressed_count++;
                accordion_count = 0;
            }

            lite_fold_t *fold = &accordion[accordion_count++];
            memcpy(fold->values, array + start, run_length * sizeof(int));
            fold->length = run_length;
            fold->last = last;
        }

        start = stop;
    }

    if (compressed_count > 0) {
        compressed[compressed_count].values =
            compressed_storage + compressed_offset;

        lite_merge_folds(accordion, accordion_count,
                         &compressed[compressed_count], reverse, NULL);

        compressed_offset += compressed[compressed_count].length;
        compressed_count++;

        lite_merge_folds(compressed, compressed_count, NULL, reverse, array);
    }
    else {
        lite_merge_folds(accordion, accordion_count, NULL, reverse, array);
    }

    return 0;
}


/* ===== STANDARD HELPERS ================================================== */

// Each element from the array is pulled into the fold in the accordion based on "first fit" principle.
static int bellows_pull_singles(const int *array, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working) {
    for (size_t i = 0; i < length; i++) {
        int value = array[i];
        bool appended = false;

        for (size_t j = 0; j < *count; j++) {
            fold_t *f = &accordion[j];
            int first = f->values[0];
            int last = f->last;

            if (first == last || (first < last ? value >= last : value <= last)) {
                if (fold_append_single(f, value)) {
                    return -1;
                }

                appended = true;
                break;
            }
        }

        if (!appended) {
            if (*count == MAX_FOLDS && compress(accordion, count, compressed, reverse, merge_function, working)) {
                return -1;
            }

            if (fold_append_single(&accordion[(*count)++], value)) {
                return -1;
            }
        }
    }

    return 0;
}

// Identify monotonic runs in the array and pull them into folds in the accordion.
static int bellows_pull_runs(const int *array, size_t length, fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working) {
    for (size_t start = 0; start < length;) {
        size_t end = start + 1;
        int first = array[start];

        while (end < length && array[end] == first) {
            end++;
        }

        if (end < length) {
            bool ascending = array[end++] > first;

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

        if (*count >= EXTEND_MIN_FOLDS && end - start < EXTEND_RUN_LENGTH) {
            size_t small_folds = 0;

            for (size_t i = 0; i < *count; i++) {
                if (accordion[i].length <= EXTEND_MAX_FOLD_LENGTH) {
                    small_folds++;
                }
            }

            if (small_folds >= EXTEND_MIN_FOLDS) {
                size_t remaining = length - start;
                size_t extended = remaining < EXTEND_RUN_LENGTH
                    ? remaining : EXTEND_RUN_LENGTH;

                int buffer[EXTEND_RUN_LENGTH];

                memcpy(buffer, array + start, extended * sizeof(int));

                // Insertion sort.
                for (size_t i = 1; i < extended; i++) {
                    int value = buffer[i];
                    size_t j = i;

                    while (j > 0 && matches(value, buffer[j - 1], false, reverse)) {
                        buffer[j] = buffer[j - 1];
                        j--;
                    }

                    buffer[j] = value;
                }

                if (*count == MAX_FOLDS && compress(accordion, count, compressed, reverse, merge_function, working)) {
                    return -1;
                }

                if (fold_append(&accordion[(*count)++], buffer, extended)) {
                    return -1;
                }

                start += extended;
                continue;
            }
        }

        int last = array[end - 1];
        bool ascending = first <= last;
        bool descending = first >= last;
        bool appended = false;

        for (size_t i = 0; i < *count; i++) {
            fold_t *f = &accordion[i];
            int fold_last = f->last;
            int fold_first = f->values[0];

            if ((ascending & (fold_last <= first) & (fold_first <= fold_last)) | (descending & (fold_last >= first) & (fold_first >= fold_last))) {
                if (fold_append(f, array + start, end - start)) {
                    return -1;
                }

                appended = true;
                break;
            }
        }

        if (!appended) {
            if (*count == MAX_FOLDS && compress(accordion, count, compressed, reverse, merge_function, working)) {
                return -1;
            }

            if (fold_append(&accordion[(*count)++], array + start, end - start)) {
                return -1;
            }
        }

        start = end;
    }

    return 0;
}

// Merges several folds into a single fold using balanced pairwise merging.
static int bellows_push(fold_t *folds, size_t count, fold_t *result, bool reverse, merge_func_t merge_function) {
    if (count == 1) {
        normalize(&folds[0], reverse);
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

            folds[out++] = merged;
        }

        if (count & 1U) {
            folds[out++] = folds[count - 1];
            folds[count - 1] = (fold_t){0};
        }

        count = out;
    }

    if (count) {
        return fold_append(result, folds[0].values, folds[0].length);
    }

    return 0;
}

// Adds just one element at the end of the fold.
static int fold_append_single(fold_t *fold, int value) {
    if (fold->length == fold->capacity) {
        return fold_append(fold, &value, 1);
    }

    fold->values[fold->length++] = value;
    fold->last = value;

    return 0;
}

// Adds one or more elements at the end of the fold, reallocates before if necessary, and updates the metadata accordingly.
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

        size_t capacity = fold->capacity ? fold->capacity : STARTING_CAPACITY;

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

// Adds a fully merged single fold into a collection of folds.
static int fold_into_collection(fold_list_t *list, fold_t *fold) {
    if (list->length == list->capacity) {
        if (list->capacity > SIZE_MAX / sizeof(fold_t) / 2) {
            return -1;
        }

        size_t capacity = list->capacity ? list->capacity * 2 : 8;
        fold_t *p = MEM_REALLOC(list->values, capacity * sizeof(fold_t));

        if (!p) {
            return -1;
        }

        list->values = p;
        list->capacity = capacity;
    }

    list->values[list->length++] = *fold;
    *fold = (fold_t){0};

    return 0;
}

// Compress folds in accordion into a single fold and add it to collection.
static int compress(fold_t *accordion, size_t *count, fold_list_t *compressed, bool reverse, merge_func_t merge_function, fold_t *working) {
    fold_t result = {0};

    size_t needed = 0;

    for (size_t i = 0; i < *count; i++) {
        needed += accordion[i].length;
    }

    if (needed > compressed->storage_capacity - compressed->storage_length) {
        return -1;
    }

    if (!compressed->storage) {
        compressed->storage = MEM_MALLOC(
            compressed->storage_capacity * sizeof(int)
        );

        if (!compressed->storage) {
            return -1;
        }
    }

    result.values = compressed->storage + compressed->storage_length;
    result.capacity = needed;
    result.borrowed = true;

    fold_t *source = accordion;
    fold_t *destination = working;
    size_t remaining = *count;

    while (remaining > 2) {
        size_t out = 0;

        for (size_t i = 0; i + 1 < remaining; i += 2) {
            if (merge_function(&source[i], &source[i + 1], &destination[out], reverse)) {
                return -1;
            }

            out++;
        }

        if (remaining & 1U) {
            fold_t *last = &source[remaining - 1];

            fold_clear(&destination[out]);

            if (fold_append(&destination[out], last->values, last->length)) {
                return -1;
            }

            out++;
        }

        remaining = out;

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
        normalize(&source[0], reverse);

        if (fold_append(&result, source[0].values, source[0].length)) {
            goto cleanup;
        }
    }

    if (fold_into_collection(compressed, &result)) {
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

// Merges two monotonic folds into a single monotonic fold.
static int merge(fold_t *left, fold_t *right, fold_t *result, bool reverse, bool galloping) {
    size_t capacity = left->length + right->length;

    if (capacity > result->capacity) {
        if (result->borrowed) {
            return -1;
        }

        int *p = result->values ? MEM_REALLOC(result->values, capacity * sizeof(int)) : MEM_MALLOC(capacity * sizeof(int));

        if (!p) {
            return -1;
        }

        result->values = p;
        result->capacity = capacity;
    }

    fold_clear(result);

    normalize(left, reverse);
    normalize(right, reverse);

    // Concatenate the two folds if possible.
    if (matches(left->last, right->values[0], true, reverse)) {
        return fold_append(result, left->values, left->length) || fold_append(result, right->values, right->length) ? -1 : 0;
    }
    else if (matches(right->last, left->values[0], true, reverse)) {
        return fold_append(result, right->values, right->length) || fold_append(result, left->values, left->length) ? -1 : 0;
    }

    size_t left_index = 0;
    size_t right_index = 0;

    if (galloping) {
        // Galloping search optimization.
        size_t left_streak = 0;
        size_t right_streak = 0;

        while (left_index < left->length && right_index < right->length) {
            if (matches(left->values[left_index], right->values[right_index], true, reverse)) {
                result->values[result->length++] = left->values[left_index++];

                left_streak++;
                right_streak = 0;

                if (left_streak >= GALLOP_THRESHOLD && left_index < left->length) {
                    size_t end = gallop(left->values, left_index, left->length, right->values[right_index], true, reverse);

                    memcpy(result->values + result->length, left->values + left_index, (end - left_index) * sizeof(int));
                    result->length += end - left_index;

                    left_index = end;
                    left_streak = 0;
                }
            }
            else {
                result->values[result->length++] = right->values[right_index++];

                right_streak++;
                left_streak = 0;

                if (right_streak >= GALLOP_THRESHOLD && right_index < right->length) {
                    size_t end = gallop(right->values, right_index, right->length, left->values[left_index], false, reverse);

                    memcpy(result->values + result->length, right->values + right_index, (end - right_index) * sizeof(int));
                    result->length += end - right_index;

                    right_index = end;
                    right_streak = 0;
                }
            }
        }
    }
    else {
        // Regular two-way merge.
        while (left_index < left->length && right_index < right->length) {
            if (matches(left->values[left_index], right->values[right_index], true, reverse)) {
                result->values[result->length++] = left->values[left_index++];
            }
            else {
                result->values[result->length++] = right->values[right_index++];
            }
        }
    }

    if (result->length) {
        result->last = result->values[result->length - 1];
    }

    // Concatenate the remaining elements from either fold.
    return fold_append(result, left->values + left_index, left->length - left_index) || fold_append(result, right->values + right_index, right->length - right_index) ? -1 : 0;
}

// Does a galloping merge.
static int merge_galloping(fold_t *left, fold_t *right, fold_t *result, bool reverse) {
    if (left->length < MIN_LEN || right->length < MIN_LEN) {
        return merge(left, right, result, reverse, false);
    }

    return merge(left, right, result, reverse, true);
}

// Use galloping search to efficiently find the first element
static size_t gallop(const int *values, size_t start, size_t size, int target, bool inclusive, bool reverse) {
    size_t step = 1;
    size_t remaining = size - start;

    // Exponential search
    while (step <= remaining && matches(values[start + step - 1], target, inclusive, reverse)) {
        if (step > remaining / 2) {
            step = remaining + 1;
            break;
        }

        step *= 2;
    }

    size_t low = start + step / 2;
    size_t high = start + (step < remaining ? step : remaining);

    // Binary search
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

// Does a regular merge.
static int merge_regular(fold_t *left, fold_t *right, fold_t *result, bool reverse) {
    return merge(left, right, result, reverse, false);
}

// Combines all folds into a single fold.
static int k_way_merge(fold_t *folds, size_t count, fold_t *result, bool reverse) {
    if (count <= PAIRWISE_MAX_FOLDS) {
        return pairwise_merge(folds, count, result, reverse);
    }

    if (count == 1) {
        normalize(&folds[0], reverse);
    }

    while (count > 1) {
        if (count <= MAX_HEAP_SIZE) {
            return heap_merge(folds, count, result, reverse);
        }

        size_t out = 0;

        for (size_t i = 0; i < count;) {

            size_t group = (count - i < MAX_HEAP_SIZE ? (count - i) : MAX_HEAP_SIZE);

            if (group == 1) {
                if (out != i) {
                    folds[out] = folds[i];
                    folds[i] = (fold_t){0};
                }
            }
            else {
                fold_t merged = {0};

                if (heap_merge(folds + i, group, &merged, reverse)) {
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

    if (count) {
        return fold_append(result, folds[0].values, folds[0].length);
    }

    return 0;
}

// ???
static int pairwise_merge(fold_t *folds, size_t count, fold_t *result, bool reverse) {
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

            folds[out++] = merged;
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

// Actual merge implementation of k-way merge.
static int heap_merge(fold_t *folds, size_t count, fold_t *result, bool reverse) {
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
        normalize(&folds[i], reverse);
        heap[i] = (heap_node_t){i, 0, folds[i].values[0]};
    }

    for (size_t i = count / 2; i > 0; --i) {
        heap_down(heap, count, i - 1, reverse);
    }

    while (count) {
        heap_node_t node = heap[0];
        result->values[result->length++] = node.value;

        if (++node.index == folds[node.fold].length) {
            heap[0] = heap[--count];
        }
        else {
            node.value = folds[node.fold].values[node.index];
            heap[0] = node;
        }

        heap_down(heap, count, 0, reverse);
    }

    result->last = result->values[result->length - 1];

    return 0;
}

// Reorders the heap, if necessary, to maintain the heap property.
static void heap_down(heap_node_t *heap, size_t count, size_t i, bool reverse) {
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

// Defines which heap node has higher priority.
static bool heap_before(heap_node_t a, heap_node_t b, bool reverse) {
    if (a.value == b.value) {
        return a.fold < b.fold;
    }

    return (reverse ? (a.value > b.value) : (a.value < b.value));
}

// Evaluates whether the array is mostly ordered or not.
static bool detect_order(const int *array, bool *use_singles) {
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

// Make sure the monotonic order within a fold is correct, and if not, reverse it.
static void normalize(fold_t *fold, bool reverse) {
    if (!fold->length) {
        return;
    }

    if (reverse ? fold->values[0] < fold->last : fold->values[0] > fold->last) {
        for (size_t i = 0; i < fold->length / 2; i++) {
            int temp = fold->values[i];
            fold->values[i] = fold->values[fold->length - 1 - i];
            fold->values[fold->length - 1 - i] = temp;
        }

        fold->last = fold->values[fold->length - 1];
    }
}

// Compare two values based on inclusiveness and reverse order.
static bool matches(int value, int target, bool inclusive, bool reverse) {
    if (reverse) {
        return (inclusive ? (value >= target) : (value > target));
    }

    return (inclusive ? (value <= target) : (value < target));
}

// Clears fold for reuse instead of freeing its memory.
static void fold_clear(fold_t *fold) {
    fold->length = 0;
    fold->last = 0;
}

// Removes fold that is not needed anymore, but leaves its struct intact for reuse.
static void fold_free(fold_t *fold) {
    if (!fold->borrowed) {
        MEM_FREE(fold->values);
    }

    *fold = (fold_t){0};
}


/* ===== LITE HELPERS ================================================== */

static void lite_merge_folds(lite_fold_t *folds, size_t fold_count, lite_fold_t *result, bool reverse, int *output) {
    for (size_t i = 0; i < fold_count; i++) {
        lite_fold_t *fold = &folds[i];
        int first = fold->values[0];
        int last = fold->values[fold->length - 1];

        if (reverse ? (first < last) : (first > last)) {
            for (size_t j = 0; j < fold->length / 2; j++) {
                int temp = fold->values[j];
                fold->values[j] = fold->values[fold->length - 1 - j];
                fold->values[fold->length - 1 - j] = temp;
            }
        }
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

            destination[i / 2].values = storage[current] + offset;
            offset += left->length + right->length;

            if ((reverse ? (left->values[left->length - 1] >= right->values[0]) : (left->values[left->length - 1] <= right->values[0]))) {
                memcpy(destination[i / 2].values, left->values, left->length * sizeof(int));
                memcpy(destination[i / 2].values + left->length, right->values, right->length * sizeof(int));

                destination[i / 2].length = left->length + right->length;
                continue;
            }
            else if ((reverse ? (right->values[right->length - 1] >= left->values[0]) : (right->values[right->length - 1] <= left->values[0]))) {
                memcpy(destination[i / 2].values, right->values, right->length * sizeof(int));
                memcpy(destination[i / 2].values + right->length, left->values, left->length * sizeof(int));

                destination[i / 2].length = right->length + left->length;
                continue;
            }

            lite_fold_t *result_fold = &destination[i / 2];
            size_t result_index = 0;
            size_t left_index = 0;
            size_t right_index = 0;

            int left_value = left->values[0];
            int right_value = right->values[0];

            while (true) {
                if (reverse ? (left_value >= right_value) : (left_value <= right_value)) {
                    result_fold->values[result_index++] = left_value;
                    left_index++;

                    if (left_index == left->length) {
                        break;
                    }

                    left_value = left->values[left_index];
                }
                else {
                    result_fold->values[result_index++] = right_value;
                    right_index++;

                    if (right_index == right->length) {
                        break;
                    }

                    right_value = right->values[right_index];
                }
            }

            if (left_index < left->length) {
                memcpy(result_fold->values + result_index, left->values + left_index, (left->length - left_index) * sizeof(int));
            }
            else {
                memcpy(result_fold->values + result_index, right->values + right_index, (right->length - right_index) * sizeof(int));
            }

            result_fold->length = left->length + right->length;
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
