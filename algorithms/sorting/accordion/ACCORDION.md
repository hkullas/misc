# Accordion Sort

Accordion Sort is an original sorting algorithm designed and developed by Heikki Kullas in 2026.

## Introduction

An experimental, adaptive, comparison-based sorting algorithm originally prototyped in Python and later ported to C for performance analysis and optimization.

The algorithm distributes elements into a limited number of monotonic subsequences called *folds*. When the accordion reaches its capacity, the folds are compressed through merging. This process continues until all elements have been processed, after which the remaining folds are merged into the final sorted sequence.

| Property | Description |
| :--- | :--- |
| Paradigm | Adaptive, comparison-based |
| Best-case time complexity | O(n) |
| Average-case time complexity | O(n log n), expected |
| Worst-case time complexity | O(n log n) |
| Auxiliary space complexity | O(n) |
| Stable | No |
| In-place | No |

Complexity bounds assume a fixed active fold limit and balanced or heap-based merging. The expected average-case bound has not been formally established.

### Use of AI & Purpose of this project

AI was used for research, documentation and an assist to refactor the original Python implementation into C.

Also, for the "Optimized" version, AI was given much more freedom to explore algorithmic improvements. And this was one of the purposes as well, to see how AI would approach something that is more "unique" and less well-known than the typical sorting algorithms.

> Spoilers: it definitely tried very hard to push for the Timsort-esque approach (identifying runs, using Insertion sort, etc.), which I eventually allowed to some extent.

The code ended up being super bloated and complex, even after refactoring and simplifying it multiple times. But, as an assist for profiling and analyzing test results; super helpful and useful.

For the "Lite Plus" ("The Original") version it had much stricter rules. Even though for both it was given the same goal: improve the performance and memory usage of the algorithm. And, in some cases, more precise, such as to focus on Random and Duplicates data, etc.

After all, it used more than 5x the time for the "Optimized" version due to all the hallucinations and shifting its design to be something different and non-unique.

> Oh, and I wouldn't call the current Standard+Lite version "simple" by any means... Even though this was supposed to be a "simple algorithm" (meaning; core idea, readability and maintainability).

## Original

### High-level overview

The Original processes individual elements using first-fit distribution, checking folds from oldest to newest. Each fold is ascending, descending or neutral. When no existing fold accepts an element and the fold limit has been reached, the active folds are compressed through balanced pairwise merging. After processing all elements, the compressed and remaining folds are merged into the final sorted array.

### Improvements

The improvements focused on memory management and implementation simplicity without changing the original sorting strategy.

- Reusable, dynamically sized active fold storage.
- Reusable merge workspace, alternating between temporary and destination buffers.
- Reuse of the original array as compressed fold storage.
- In-place updates of merge metadata and tighter metadata capacity bounds.
- Tuned initial fold capacity and capacity limits.
- Removal of redundant allocations, structures, parameters and operations.

| Measurement | Before | After | Change |
| :--- | ---: | ---: | ---: |
| Allocation calls | 867,954 | 8,704 | −99.00% |
| Cumulative memory | 438.48 MiB | 88.86 MiB | −79.74% |
| Peak heap | 350.97 KiB | 107.42 KiB | −69.39% |

## Optimized

### High-level overview

The Optimized extends the original concept with adaptive input analysis, monotonic run detection, insertion sort-based run extension and multiple merging strategies. Depending on input characteristics, it processes individual elements or entire runs and uses regular, galloping, balanced pairwise or heap-based merging. Smaller arrays are handled by a specialized stack-based implementation.

### Improvements

The improvements focused on both algorithmic performance and memory efficiency.

- Adaptive selection between individual elements and monotonic runs.
- Insertion sort-based extension of short runs.
- Monotonic fast paths for sorted, reverse-sorted and equal elements.
- Optimized heap operations, cached heap values and direct memory writes.
- Adaptive merging strategies and refined galloping implementation.
- Reusable fold storage, localized memory buffers and pools.
- Writing the final merge directly into the original array.
- Specialized small-array implementation with reduced stack usage.
- Threshold and capacity tuning based on benchmarks and profiling.

| Measurement | Earlier baseline (#12) | Final | Change |
| :--- | ---: | ---: | ---: |
| Allocation calls | 2,811,372 | 33,335 | −98.81% |
| Cumulative memory | 399.37 MiB | 91.07 MiB | −77.20% |
| Peak heap | 94.12 KiB | 147.44 KiB | +56.65% |

Historical total sorting times are excluded from the improvement tables because benchmark iteration counts changed during development.

## Final performance comparison

Both implementations were benchmarked using the same test configuration: 21,200 performance iterations across five input sizes and eight input distributions. Both passed all 979,982 correctness tests.

### Performance by input size

| Elements | Original | Optimized | Original time difference |
| ---: | ---: | ---: | ---: |
| 100 | 3.129 µs | **1.939 µs** | +61.3% |
| 1,000 | 22.899 µs | **20.716 µs** | +10.5% |
| 10,000 | 255.121 µs | **232.829 µs** | +9.6% |
| 100,000 | 2.889 ms | **2.798 ms** | +3.3% |
| 1,000,000 | 33.762 ms | **32.706 ms** | +3.2% |
| **Total** | **4.181 s** | **4.010 s** | **+4.3%** |

### Performance by input distribution

Average sorting time for 1,000,000 elements.

| Distribution | Original | Optimized | Original time difference |
| :--- | ---: | ---: | ---: |
| Random | 59.458 ms | **55.024 ms** | +8.1% |
| Duplicates | 59.748 ms | **59.652 ms** | +0.2% |
| Nearly sorted | **13.110 ms** | 20.796 ms | −37.0% |
| Mixed runs | 3.969 ms | **3.804 ms** | +4.4% |
| Sorted | 2.589 ms | **0.800 ms** | +223.5% |
| Reverse sorted | 2.738 ms | **0.580 ms** | +371.9% |
| Few unique | 20.702 ms | **9.609 ms** | +115.4% |
| All equal | 2.235 ms | **0.579 ms** | +285.8% |

### Memory efficiency

Measured over 1,000 iterations of 10,000 elements.

| Measurement | Original | Optimized | Original difference |
| :--- | ---: | ---: | ---: |
| Malloc calls | 2,000 | 12,140 | −83.5% |
| Realloc calls | 6,704 | 21,195 | −68.4% |
| Total allocation calls | 8,704 | 33,335 | −73.9% |
| Free calls | 6,000 | 29,780 | −79.9% |
| Cumulative memory | 88.86 MiB | 91.07 MiB | −2.4% |
| Peak heap | 107.42 KiB | 147.44 KiB | −27.1% |
| Remaining allocated memory | 0 B | 0 B | — |
| Estimated stack usage | 552 B | 7,504 B | −92.6% |

Stack usage is estimated from compiler-generated stack usage reports for the large-array execution paths, not measured at runtime. The Optimized uses its specialized Lite implementation for the 100-element benchmark. Runtime differences are based on separate benchmark runs and may include measurement variability.

## Conclusion

Despite its considerably simpler implementation, the Original achieves competitive performance while requiring fewer allocations and less memory. The Optimized is particularly effective on small arrays, monotonic inputs and inputs containing few unique values, whereas the Original performs significantly better on nearly sorted inputs.

The Original takes only 4.3% longer overall, demonstrating the effectiveness of the original sorting strategy without additional algorithmic optimizations.
