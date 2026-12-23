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
