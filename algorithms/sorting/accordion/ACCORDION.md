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
test.py total sort time *       : less than 5s     : 5,254s
total allocation calls **       : less than 25k    : 33 335
cumulative allocation (MiB) *** : less than 150MiB : 91,07MiB (reached!)
peak memory (MiB) ***           : less than 150KiB : 147,44KiB (reached!)
```

> \* 100 elements @ 100k iterations, 1k elements @ 10k iterations, 10k elements @ 1k iterations, 100k elements @ 500 iterations, and 1mil elements @ 100 iterations (with different kind of data, see more in [test.py](test.py))

> \*\* malloc and realloc

> \*\*\* 10k elements @ 1k iterations

## Purpose

The primary purpose of this project is to explore algorithm design, adaptive sorting strategies, memory management, performance profiling (`Intel VTune Profiler`) and low-level optimization rather than to replace existing sorting algorithms.

## Tests

Current tests can be found here: [test.py](test.py). (_Yes, as a `*.dll` library..._)

### Improvement Ideas

#### Should be quick and fast to implement

> Done!

#### Slightly more work to implement

> Done!

#### Memory management in general

> Done!

#### Algorithmic experiments

> Done!

#### Backlog from Python prototype

> Done!

#### Incoming ideas...

> Done!

#### Improvements from VTuner profiling

> Done!
