# Prompts

> _If there are any mistakes in the initial guidelines, I have added some clarifications in blockquotes; AI vs AI review, basically._

These are the initial guidelines from AI on how to create these algorithms.

In some cases follow-up questions were asked which are not listed here, though some other information (e.g. some formulas) can be listed here even though they were not part of the initial guideline.

## Simple

### Bubble

1. **Go through the list from left to right.** Look at two items next to each other.
2. **Swap them if they're in the wrong order.** If the left one is bigger, switch their places.
3. **Keep going to the end.** The biggest value will have bubbled up to the far right.
4. **Repeat from the start.** Do the same walk again, but skip the last spot since it's already in place.
5. **Keep repeating until nothing moves.** When a full walk makes no swaps, the list is sorted.

### Selection

1. **Look through the whole list.** Find the smallest value.
2. **Move it to the front.** Swap it with whatever is in the first spot.
3. **Ignore the front and repeat.** Now look for the smallest value in the rest of the list, not counting the spot you just filled.
4. **Keep going until you run out of items.** Each pass puts the next smallest value into its place, one at a time.
5. **Stop when the list is sorted.** Once every spot is filled, the list is in order.

### Insertion

1. **Treat the first item as sorted.** A list with just one item is already in order.
2. **Take the next item.** Look at the item just after the sorted part.
3. **Slide it into place.** Compare it with the items to its left, moving backward. Shift any bigger items one spot to the right until you find where it belongs.
4. **Drop it in.** Place the item in the open spot.
5. **Repeat for the rest.** Keep taking the next unsorted item and inserting it into the sorted part until nothing is left.

### Cocktail Shaker

> Will be added later...

### Comb

> Will be added later...

## Divide and Conquer

### Merge

1. **Split the list in half.** Keep splitting each piece into two until every piece holds just one item.
2. **A single item is already sorted.** Stop splitting once a piece can't be split any further.
3. **Merge two sorted pieces.** Look at the front item of each piece and take the smaller one into a new list.
4. **Keep merging.** Repeat until one piece runs out, then copy the rest of the other piece onto the end.
5. **Combine up the levels.** Merge neighboring sorted pieces together, pair by pair, until the whole list is one sorted list.

### Quick

> _Step 2: Items equal to the pivot must also be partitioned or handled separately._

1. **Pick a pivot.** Choose one item in the list to act as the pivot. A common choice is the last item.
2. **Split around the pivot.** Move every smaller item to its left and every bigger item to its right.
3. **Place the pivot.** The pivot is now in its final sorted spot, so leave it alone.
4. **Repeat on each side.** Apply the same steps to the left part and the right part separately.
5. **Stop when pieces are tiny.** A piece with zero or one item is already sorted, so the whole list is in order once every piece is done.

### Heap

> _Step 1 and 4: Each parent must be greater than or equal to its children, not strictly greater._

1. **Build a max heap.** Arrange the list as a binary tree where every parent is bigger than its children. Start from the last parent and work backward, sinking each one down to its correct place.
2. **Move the top to the end.** The biggest value sits at the root. Swap it with the last item in the unsorted part.
3. **Shrink the heap.** Ignore the last spot now, since it holds its final value.
4. **Fix the heap again.** Sink the new root down until every parent is bigger than its children.
5. **Repeat until empty.** Keep swapping the root to the end and fixing the heap until only one item is left.

### Shell

> Will be added later...

## Hybrids

### Intro

1. **Start like quick sort.** Pick a pivot and split the list into smaller and bigger pieces around it.
2. **Watch the recursion depth.** Keep a count of how many levels deep the splitting has gone. Quick sort can slow down badly on unlucky inputs, so this count is the warning sign.
3. **Switch to heap sort if it goes too deep.** When the depth passes a set limit, stop splitting that piece the quick way and sort it with heap sort instead.
4. **Use insertion sort for small pieces.** When a piece gets very small, sort it with insertion sort, since that is fast for tiny lists.
5. **Finish the whole list.** Keep going until every piece is sorted, so the result has quick sort's speed and heap sort's safety.

### Tim

> _Steps 1, 2 and 4: Natural ascending and descending runs are identified first. Descending runs are reversed, and short runs are extended using insertion sort. Not every run requires insertion sort._

1. **Split the list into small runs.** Divide the list into short chunks, usually around 32 to 64 items each.
2. **Sort each run with insertion sort.** Insertion sort is quick on small pieces, so sort every chunk with it.
3. **Merge the runs.** Merge neighboring sorted runs together, the same way merge sort does.
4. **Use natural runs when present.** Real data often has stretches already in order. Tim sort spots these and reuses them instead of re-sorting them.
5. **Repeat until one run is left.** Keep merging until the whole list is one sorted list.

### Drift

> Will be added later...

# Specials

### Patience

1. **Start with no piles.** Take items from the list one at a time.
2. **Place each item on a pile.** Choose the leftmost pile whose top is greater than or equal to it. If none exists, start a new pile on the right.
3. **Take the smallest pile top.** Move it to the output.
4. **Repeat until all piles are empty.** Each item you take is the next one in sorted order.

### Counting

> Will be added later...

### Radix

> Will be added later...

### Bucket

> Will be added later...
