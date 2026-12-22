# Improvements

> All attempts are also documented here, with (at least some kind of documentation, hopefully...)

1. `fold_append`: increasing starting capacity from 1 -> 16, 32 or 64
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

5. `heap_node_t`: caching the value of elements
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
