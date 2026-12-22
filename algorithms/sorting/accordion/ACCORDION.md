# Accordion Sort

Accordion Sort is an original sorting algorithm designed and developed by Heikki Kullas in 2026.

## Introduction

Experimental and adaptive comparison-based sorting algorithm originally prototyped in Python and later ported to C for performance analysis and optimization.

The algorithm distributes elements into a limited number of monotonic subsequences called _folds_. When the accordion reaches its capacity, the folds are compressed through merging. This process continues until all elements have been processed, after which the remaining folds are merged into the final sorted sequence.

The current implementation combines first-fit element distribution, monotonic run detection, baalnced pairwise merging, galloping search and heap-based k-way merging.

| **Property** | **Description** |
| :--- | :--- |
| Paradigm | Adaptive, comparison-based |
| Best-case time complexity | O(n) |
| Average-case time complexity | O(n log n), expected |
| Worst-case time complexity | O(n log n) |
| Auxiliary space compelxity | O(n) |
| Stable | No |
| In-place | No |

## Target

After some consideration, thinking, initial profiling and optimizations, and (of course) consulting AI, I have set a target for this project. **Without making any considerable changes to the core idea of this algorithm itself, these are the numbers I am trying to reach:**

```
test.py total sort time *       : less than 5s
total allocation calls **       : less than 25k
cumulative allocation (MiB) *** : less than 150MiB
peak memory (MiB) ***           : less than 150KiB
```

> \* 100 elements @ 100k iterations, 1k elements @ 10k iterations, 10k elements @ 1k iterations, 100k elements @ 500 iterations, and 1mil elements @ 100 iterations (with different kind of data, see more in [test.py](test.py))

> \*\* malloc and realloc

> \*\*\* 10k elements @ 1k iterations

## Purpose

The primary purpose of this project is to explore algorithm design, adaptive sorting strategies, memory management, performance profiling (`Intel VTune Profiler`) and low-level optimization rather than to replace existing sorting algorithms.

## Tests

Current tests can be found here: [test.py](test.py). (_Yes, as a `*.dll` library...)

Latest run:

```
===== COLLECTIVE BENCHMARK SUMMARY =====
Elements   Iterations     sorted (us)   Accordion (us)   Difference
100        100000         2.84          2.76             -2.79%
1000       10000          35.99         40.69            +13.08%
10000      1000           491.49        446.28           -9.20%
100000     500            6471.93       4783.69          -26.09%
1000000    100            102725.94     53250.31         -48.16%
----------------------------------------------------------------------
Overall    111600         131.21        79.26            -39.59%
Total sorting time: sorted = 14.644s | Accordion = 8.846s
Overall averages are weighted by iteration count. Negative difference means Accordion is faster.
```

### Improvement Ideas

#### Done and tested

> Some more information can be found in [IMPROVEMENTS.md](IMPROVEMENTS.md).

> Initial baseline: **16,332s**

1. `fold_append`: increasing starting capacity from 1 -> 16, 32 or 64
2. `merge`: allocating result's capacity beforehand
3. `heap_merge`: allocating result's capacity beforehand
4. `heap_before`: direct comparison without `matches`
5. `heap_node_t`: caching the value of elements
6. `heap_down`: hole-based sift-down
7. `bellows_pull_runs`: identifying the direction outside the while loop
8. `detect_order`: early return if threshold is reached
9. `MAX_HEAP_SIZE`: try and compare different values

> Cumulative improvement: **+45,53%** (8,897s)

10. `heap_merge`: direct memory write without `fold_append`
11. `merge`: direct memory write without `fold_append`
12. `fold_append_single`: new, specialized function to write only one element

> Cumulative allocation: 399,37MiB; Peak memory: 94,12KiB

21. reuse of the active folds' memory

> Cumulative allocation: 211,70MiB; Peak memory: 126,42KiB

22. `bellows_push`: reusing memory buffers --> **failed attempt**
23. `k_way_merge`: reusing memory buffers --> **most likely failed attempt based on experience from #22**

#### Should be quick and fast to implement

> Done!

#### Slightly more work to implement

13. `merge`: caching current left and right elements
14. `merge`: removal of streak counters
15. `merge`: moving the gallop check outside of the loop
16. `fold_t`: caching first element
17. `fold_t`: saving direction to metadata
18. `bellows_pull_runs`: defining run direction before fit-checks
19. `standard_accordion_sort`: similar monotonic fast path than in lite-version
20. writing the last merge directly to the original array

#### Memory management in general

> Done!

#### Algorithmic experiments

25. `bellows_pull_singles` and `bellows_pull_runs`: first fit (current) vs best fit vs other similar strategies
26. singles (`bellows_pull_singles`) vs runs (`_runs`) vs adaptive
27. `detect_order`: re-evaluation
28. `gallop`: alternative search algorithms

#### Backlog from Python prototype

29. `bellows_pull_singles` and `bellows_pull_runs`: favoring the smallest fold
30. `bellows_pull_singles` and `bellows_pull_runs`: fit check for folds in reverse order
31. `bellows_pull_singles` and `bellows_pull_runs`: fit check for folds in alternating order
32. `bellows_pull_singles` and `bellows_pull_runs`: fit check for folds in random order
33. `bellows_pull_runs`: always placing monotonic runs (with the length of at least _X_) in new fold
34. `bellows_pull_singles` and `bellows_pull_runs`: simplifying fit-checks in if conditions
35. new set of benchmarks for different `define` macro values
