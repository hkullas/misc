// AI-implemented intro sort for comparison tests.

#include <stdbool.h>
#include <stddef.h>

#define INSERTION_THRESHOLD 16U

static inline bool before(int a, int b, bool reverse) {
    return reverse ? a > b : a < b;
}

static inline void swap(int *a, int *b) {
    int temp = *a;
    *a = *b;
    *b = temp;
}

static void insertion_sort(int *array, size_t length, bool reverse) {
    for (size_t i = 1; i < length; ++i) {
        int value = array[i];
        size_t j = i;

        while (j > 0 && before(value, array[j - 1], reverse)) {
            array[j] = array[j - 1];
            --j;
        }

        array[j] = value;
    }
}

static void sift_down(int *array, size_t length, size_t root, bool reverse) {
    int value = array[root];

    while (root < length / 2) {
        size_t child = root * 2 + 1;

        if (child + 1 < length &&
            before(array[child], array[child + 1], reverse)) {
            ++child;
        }

        if (!before(value, array[child], reverse)) {
            break;
        }

        array[root] = array[child];
        root = child;
    }

    array[root] = value;
}

static void heap_sort(int *array, size_t length, bool reverse) {
    for (size_t i = length / 2; i > 0; --i) {
        sift_down(array, length, i - 1, reverse);
    }

    for (size_t end = length; end > 1; --end) {
        swap(&array[0], &array[end - 1]);
        sift_down(array, end - 1, 0, reverse);
    }
}

static inline int median_of_three(int a, int b, int c) {
    if (a < b) {
        if (b < c) return b;
        return a < c ? c : a;
    }

    if (a < c) return a;
    return b < c ? c : b;
}

static size_t partition(int *array, size_t length, bool reverse) {
    int pivot = median_of_three(
        array[0],
        array[length / 2],
        array[length - 1]
    );

    size_t left = 0;
    size_t right = length - 1;

    while (true) {
        while (before(array[left], pivot, reverse)) {
            ++left;
        }

        while (before(pivot, array[right], reverse)) {
            --right;
        }

        if (left >= right) {
            return left;
        }

        swap(&array[left], &array[right]);
        ++left;
        --right;
    }
}

static void intro_sort(
    int *array,
    size_t length,
    size_t depth,
    bool reverse
) {
    while (length > INSERTION_THRESHOLD) {
        if (depth == 0) {
            heap_sort(array, length, reverse);
            return;
        }

        --depth;

        size_t split = partition(array, length, reverse);
        size_t right_length = length - split;

        if (split < right_length) {
            intro_sort(array, split, depth, reverse);
            array += split;
            length = right_length;
        }
        else {
            intro_sort(array + split, right_length, depth, reverse);
            length = split;
        }
    }

    insertion_sort(array, length, reverse);
}

__declspec(dllexport)
int introsort(int *array, size_t length, bool reverse) {
    if (!array && length != 0) {
        return -1;
    }

    if (length <= 1) {
        return 0;
    }

    size_t depth = 0;

    for (size_t n = length; n > 1; n >>= 1) {
        ++depth;
    }

    intro_sort(array, length, depth * 2, reverse);

    return 0;
}
