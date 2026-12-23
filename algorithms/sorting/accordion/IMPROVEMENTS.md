# Improvements

> All attempts are also documented here, with (at least some kind of documentation, hopefully...)

## First set

**1. `fold_append`: increasing starting capacity from 1 -> 16, 32 or 64**
  - huge difference
  - time improvement when raising it from 1 to 16:
    - 100, 1k, 10k, 100k, and 1mil elements: -0,4%, +37,0%, +33,4%, +29,3% and +27,1%, respectively
    - total: **+28,02%**
  - small improvement from 16->32 and 32->64
  - settling for 32

2. `merge`: allocating result's capacity beforehand
  - slight improvement in time
  - though, for memory it should be overall better (not doing any memory profiling at the moment, **yet**)

3. `heap_merge`: allocating result's capacity beforehand
  - same as with the earlier one above this

4. `heap_before`: direct comparison without `matches`
  - no noticeable difference in performance, most likely due to compiler already optimizing it with -O3 flag
  - still, keeping the change for readability

**5. `heap_node_t`: caching the value of elements**
  - very impactful
  - time improvements:
    - 100, 1k, 10k, 100k, 1mil elements: +2,17%, -1,27%, +15,78%, +21,11% and +22,97%, respectively
      - total: **+20,59%**

6. `heap_down`: hole-based sift-down
  - basically no performance improvement
  - keeping it due to less copying

7. `bellows_pull_runs`: identifying the direction outside the while loop
  - no performance improvement
  - keeping it due to less comparisons and better readability

8. `detect_order`: early return if threshold is reached
  - big improvement with semi-small list sizes (~1k), small or no difference on others
  - still, early returns are always better for many reasons, so keeping it

9. `MAX_HEAP_SIZE`: try and compare different values
  - surprisingly, not much difference between 64, 128, 256, 512 (original), 1024 and 2048
  - all within the error marginal
  - but, initial testing showed that 256 was the most performative and half of 512, so settling on that for now

### Interim analysis

> **Intel VTune Profiler**

| Function / Module | Before | Current | Change
| :--- | :--- | :--- | :--- |
| `ucrtbase.dll` * | 5,464s | 2,035s | -62,8% |
| `accordion.dll` | 3,748s | 3,386 | -9,7% |
| `heap_down` | 1,115s | 1,121s | +0,5% |
| `heap_before` | 0,823s | 0,185s | -77,5% |
| `fold_append` | 0,772s | 1,033s | +33,8% |
| `bellows_pull_singles` | 0,308s | 0,415s | +34,7% |
| `merge` | 0,170s | 0,247 | +45,3% |

* Basically all reallocs, etc.

| Function | CPU time | CPU time |
| :--- | :--- | :--- |
| `heap_down` | 1,121s | 33,1% |
| `fold_append` | 1,033s | 30,5% |
| `bellows_pull_singles` | 0,415s | 12,3% |
| `merge` | 0,247s | 7,3% |
| `heap_before` | 0,185s | 5,5% |
| `heap_merge` | 0,123s | 3,6% |

## Second set

10. `heap_merge`: direct memory write without `fold_append`
  - tiny improvement (most likely, really close to error marginal)
  - but keep it because this got rid of unnecessary function calls and capacity checks

11. `merge`: direct memory write without `fold_append`
  - especially "nearly sorted" and "few unique" benefitted from this
  - keeping this one, definitely

12. `fold_append_single`: new, specialized function to write only one element
  - somewhat weirdly enough, this improved larger lists more than smaller lists
  - still, win is a win, and this one is a keeper

**21. reuse of the active folds' memory**
  - _two different versions were tested and compared_
  - huge improvement in memory usage and, therefore, in performance as well
  - allocation calls -53,85%, cumulative allocation -46,99% and time -10,48% at the cost of peak memory +34,31%
  - it is definitely a keeper

22. `bellows_push`: reusing memory buffers
  - no difference; mallocs were transformed to reallocs, thus free calls happened less, but at the cost of speed
  - **this is not kept**

23. `k_way_merge`: reusing memory buffers
  - not tested; most likely same result than with #22
  - **not tested**

**24. localized memory buffer and/or pool**
  - _two different versions were tested and compared, both of them simultaneously showed the best results_
  - overall better (than after #21) in every other aspect except (numeric) amount of reallocs and, therefore, peak memory
    - average speed in all tests: -8,64% (biggest improvement in smaller list sizes, -10,43%, which is very needed!)
    - cumulative allocation: -18,64%
    - peak memory: +47,53% (currently 186,50KiB)
  - most definitely a keeper!

### Interim analysis

> **Intel VTune Profiler**

| Function / Module | Before (#12) | Current (#24) | Change
| :--- | :--- | :--- | :--- |
| `accordion.dll` | 3,301s | 2,930s | -3,3% |
| `ucrtbase.dll` | 1,995s | 0,455s | -77,2% |

| Function | CPU time | CPU time |
| :--- | :--- | :--- |
| `heap_down` | 1,143s | 39,0% |
| `merge` | 0,624s | 21,3% |
| `bellows_pull_singles` | 0,399s | 13,6% |
| `heap_merge` | 0,228s | 7,8% |
| `heap_before` | 0,138s | 4,7% |
| `fold_append_single` | 0,107s | 3,7% |

## Third set

13. `merge`: caching current left and right elements
  - no difference in performance
  - makes the code slightly more complicated, so will be discarded
  - **not kept**

14. `merge`: removal of streak counters
  - same as #13; compiler already probably optimizes this
  - **not kept**

15. `merge`: moving the gallop check outside of the loop
  - separating logic checks outside of while loops generally are better design anyways
  - on top of that, slight improvement in all list sizes
  - thus, will be kept

16. `fold_t`: caching first element
  - slight decrease in performance, which means a "no no"
  - **not kept**

17. `fold_t`: saving direction to metadata
  - no change in performance
  - **not kept**

18. `bellows_pull_runs`: defining run direction before fit-checks
  - no change in performance
  - though, maybe a slight advantage on readability
  - so will be kept even if it does not matter that much (just a personal preference)

**19. `standard_accordion_sort`: similar monotonic fast path than in lite-version**
  - huge improvement with monotonic lists, both in speed and memory usage
    - sorted, reverse sorted and all equal with 1mil elements: -52,58%, -62,76% and -60,83%, respectively
    - realloc and cumulative allocations: -0,67% and -5,44% (down to 162,86MiB), respectively
  - even though average speed was slightly decreased, considering the error marginal it is innegligible
  - definitely a keeper

**20. writing the last merge directly to the original array**
  - as expected, a huge improvement both in speed and memory usage
    - speed increase with all sizes (256+) with an average of -1,91%
    - malloc calls, cumulative memory and peak memory: -3,53%, -19,91% (down to 130,44MiB) and -20,94% (down to 147,44KiB), respectively
  - huge success, most definitely the new baseline

### Interim analysis

> Speed performance
> Different types of lists: random, duplicates, nearly sorted, mixed runs, sorted, reverse sorted, few unique and all equal

| Elements | #12 | #20 | Change |
| :--- | :--- | :--- | :--- |
| 100 | 2,73us | 2,97us | +8,79% |
| 1 000 | 44,91us | 29,45us | -34,42% |
| 10 000 | 433,59us | 327,33us | -24,51% |
| 100 000 | 4 421,88us | 3 573,06us | -19,20% |
| 1 000 000 | 49 845,42us | 40 703,30us | -18,34% |
| Total | 8,351s | 6,776s | -18,86% |

> Memory usage

| Measurement | #12 | #20 | Change |
| :--- | :--- | :--- | :--- |
| Malloc | 1 284 096 | 23 221 | -98,19% |
| Realloc | 1 527 276 | 22 141 | -98,55% |
| Allocations in total | 2 811 372 | 45 362 | -98,39% |
| Free | 3 060 699 | 283 460 | -90,74% |
| Cumulative memory | 399,37MiB | 130,44MiB | -67,34% |
| Peak memory | 94,12KiB | 147,44KiB | +56,64% |

> **Intel VTune Profiler**

| Function | CPU time | CPU time |
| :--- | :--- | :--- |
| `heap_down` | 1,116s | 40,6% |
| `merge` | 0,336s | 14,5% |
| `bellows_pull_singles` | 0,398s | 12,2% |
| `heap_merge` | 0,245s | 8,9% |
| `heap_before` | 0,168s | 6,1% |
| `fold_append_single` | 0,167s | 6,1% |

# Fourth set

25. `bellows_pull_singles` and `bellows_pull_runs`: first fit (current) vs best fit vs other similar strategies
  - best fit was not better than first fit
  - another strategy tested was "approximate best fit"
    - decision whether the fold was considered good enough was based on approximation from detect_order sample data
    - if the current value was below the threshold (5%, 10% and 20% were tested), it was appended into that fold immediately
    - this was better than best fit, but still not better than initial design of first fit
  - **not kept**

26. singles (`bellows_pull_singles`) vs runs (`_runs`) vs adaptive
  - even though this in itself did not turn into anything, it was expected
  - more value was in what it revealed:
    - singles only
      - as a whole, no speed difference
      - but with 1mil elements nearly sorted was -8,29% and mixed runs a whopping +36,93%
      - however, total allocations, cumulative memory and peak memory were -12,48%, -3,36% and +1,48% respectively
    - runs only
      - same here with the total speed difference; nada
      - memory profile slightly worse than with adaptive
      - but, few unique tests got significately slower
        - with 10k, 100k and 1mil elements 4,90x, 5,01x and 4,38x slower(!)
  - so, not keeping as is, but valuable data for future optimizations
  - **not kep**

27. `detect_order`: re-evaluation
  - the intent was to get random, duplicates and nearly sorted faster (-3,15%, -2,52% and -7,55%, respectively)
    - success
    - although reverse sorted took a somewhat bigger hit (it was already fast, so acceptable)
    - and cumulative memory also increased by 9,49%
  - nevertheless, as a trade-off, this is a win

28. `gallop`: alternative search algorithms
  - tested binary only, exponential only, linear only, interpolation only, mix-n-match, etc.
  - profiling to see the differences in certain parts of the algorithm
  - "extended adaptive" (linear for short lists -> exponential into binary for others) as a final test
  - more complicated implementation for gallop with no better performance
  - therefore, **not kept**

### Interim analysis

> Speed performance
> Different types of lists: random, duplicates, nearly sorted, mixed runs, sorted, reverse sorted, few unique and all equal

| Elements | #20 | #28 | Change |
| :--- | :--- | :--- | :--- |
| 100 | 2,87us | 2,79us | -1,76% |
| 1 000 | 29,98us | 28,75us | -4,10% |
| 10 000 | 329,29us | 309,90us | -5,89% |
| 100 000 | 3 583,70us | 3 457,59us | -3,52% |
| 1 000 000 | 40 491,45us | 38 837,47us | -4,08% |
| Total | 6,754s | 6,489s | -3,92% |

> Memory usage

| Measurement | #20 | #28 | Change |
| :--- | :--- | :--- | :--- |
| Malloc | 23 221 | 13 640 | -41,26% |
| Realloc | 22 141 | 22 606 | +2,10% |
| Allocations in total | 45 362 | 36 246 | -20,10% |
| Cumulative memory | 130,44MiB | 142,82MiB | +9,49% |
| Peak memory | 147,44KiB | 147,44KiB | 0% |

> **Intel VTune Profiler**

| Function | CPU time | CPU time |
| :--- | :--- | :--- |
| `heap_down` | 1,279s | 40,3% |
| `merge` | 0,644s | 20,3% |
| `bellows_pull_runs` | 0,351s | 11,1% |
| `heap_merge` | 0,246s | 7,8% |
| `heap_before` | 0,216s | 6,8% |

# Fourth set (continues...)

29. `bellows_pull_singles` and `bellows_pull_runs`: favoring the smallest fold
  - as expected, no performance increases but the opposite
    - interestingily, though, few unique lists took a mind boggling hit with a +438,08% increase(!)
  - **definitely not kept**

30. `bellows_pull_singles` and `bellows_pull_runs`: fit check for folds in reverse order
  - pretty much the same kind of results than with #29 (+334,85% for few unique lists)
  - **no, no, no**

31. `bellows_pull_singles` and `bellows_pull_runs`: fit check for folds in alternating order
  - same, and once again a huge increase for few uniques
    - would like to investigate further why such a dramatic increase for few unique lists...
  - **noup**

32. `bellows_pull_singles` and `bellows_pull_runs`: fit check for folds in random order
  - based on three previous tests, no reason to even test this one
  - **skipped**

33. `bellows_pull_runs`: always placing monotonic runs (with the length of at least _X_) in new fold
  - interesting findings for random and duplicates lists
  - but as a general improvement yielded no benefits whatsoever
  - **not kept**

34. `bellows_pull_singles` and `bellows_pull_runs`: simplifying fit-checks in if conditions
  - branchless comparison added to both _single and _runs functions
    - improvement in performance on average
    - however, mixed runs and few uniques took a small hit
      - tested individually and branchless comparison in _runs function only was the best that didnt impact mixed runs as much and few uniques was pretty much the same than before
  - performance improved, approved

36. `bellows_push` (for duplicates): if list consists of single values only, move it to its own list/similar data structure
  - no improvement here, for neither direction
  - **not kept**

37. `bellows_pull_runs`: run lengths for duplicates and random are way smaller than initially expected with a fold limit of 6; if _X_ amount of 6 (MAX_FOLDS) folds are _Y_ or less in length, do extension (up to _Z_) into insertion sort (similarly to timsort)
  - multiple different values for new threshold values were tested and profiled
  - total time improved significately (-12,84%)
    - also random and duplicates lists (result with 1mil elements): -13,78% and 14,99%, respectively
    - as well as cumulative memory, -36,24%, bringing it to way below 100MiB (91,07MiB to be exact)

39. `heap merge`: try different alternatives, such as losert tree, balanced pairwise merge (again), huffman merge
- loser tree
  - for smaller lists a huge win (perf)
  - for larger lists decent loss (perf)
  - memory usage skyrocketed though (+120%)
- balanced pairwise merge
  - 32 and 64 improved small list performance, no affect on larger lists or memory
- huffman merge
  - slightly less performative than bpm but a lot more cumulative memory usage
- and the judgement is, that balanced pairwise merge will be taken into use
  - 1k lists: -11,13% (others within error marginal)
  - no difference in memory usage

38. lite version: with everything known from profiling and optimizing standard version, take a look at the lite version
  a. handling monotonic runs instead of single elements
    - improved, keeping
  b. extending runs with insertion sort (#37)
    - improved, keeping
  c. optimizing merge loop
    - no improvement
  d. fold suitability check optimization
    - small improvement, keeping
  e. fold buffer structure optimization
    - huge memory improvement with the cost of a tiny speed decrease (still within error marginal, though)
  f. revisit LITE_MAX_FOLDS
    - 2 and 4 were the best values, with 4 being slightly better with stack memory management

35. new set of benchmarks for different `define` macro values
  - basically earlier fine-tuning with the macros were already ok
  - some minor changes for possibly better results were made, but nothing major
