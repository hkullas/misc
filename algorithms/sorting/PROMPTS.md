# Prompts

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

> Will be added later...

### Quick

> Will be added later...

### Heap

> Will be added later...

### Shell

> Will be added later...

## Hybrids

### Intro

> Will be added later...

### Tim

> Will be added later...

### Drift

> Will be added later...

# Specials

### Counting

> Will be added later...

### Radix

> Will be added later...

### Bucket

> Will be added later...

### Patience

> Will be added later...
