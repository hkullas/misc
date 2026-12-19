# Prompts

These are the initial guidelines from AI on how to create these algorithms.

In some cases follow-up questions were asked which are not listed here, though some other information (e.g. some formulas) can be listed here even though they were not part of the initial guideline.

## Simple

### Linear

1. **Start at the first item.** Look at the item in the first spot.
2. **Compare it with the target.** If it matches, you found it and can stop.
3. **Move to the next item.** Step one spot to the right and compare again.
4. **Keep going to the end.** Repeat until you find the target or run out of items.
5. **Report the result.** Return the position if found, or say it is not there.

### Sentinel Linear

1. **Save the last item.** Keep it so you can restore it later.
2. **Place the target at the end.** This guarantees the search will find a match.
3. **Search from the start.** Move forward until an item matches the target.
4. **Restore the last item.** Put the saved value back.
5. **Report the result.** Check whether the match was from the original list or just the sentinel.

## Divide and Conquer

### Binary

1. **Look at the middle.** Check the middle item of the sorted list.
2. **Compare with the target.** If it matches, you are done.
3. **Throw away half.** If the target is smaller, search the left half. If bigger, search the right half.
4. **Repeat on the remaining half.** Keep taking the middle and discarding half each time.
5. **Stop when nothing is left.** If the range becomes empty, the target is not in the list.

### Ternary

1. **Split into three parts.** Pick two points that divide the list into thirds.
2. **Compare with the target.** Check the value at each point against the target.
3. **Keep the right third.** If the target is smaller than the first point, search the left third. If bigger than the second point, search the right third. Otherwise search the middle third.
4. **Repeat on the smaller part.** Each step shrinks the list to one third of its size.
5. **Report the result.** Return the position if found, or say it is not there.

### Jump

> _Step 4: Scan forward from the position after the previous checked item. Return the first match, if any._

1. **Pick a jump size.** Use about the square root of the list length.
2. **Jump ahead in steps.** Check items at every jump-size position, moving forward.
3. **Stop at the first bigger value.** When a checked item is bigger than the target, the target can only be in the block before it.
4. **Walk back one step at a time.** Scan that block from its start with a linear search.
5. **Report the result.** Return the position if found, or say it is not there.

### Exponential

1. **Check the first item.** If it matches the target, you are done.
2. **Double the index.** Check positions 1, 2, 4, 8, and so on, until you pass the target or reach the end.
3. **Find the range.** The target must lie between the last position checked and the one before it.
4. **Binary search that range.** Use binary search on just that part of the list.
5. **Report the result.** Return the position if found, or say it is not there.

### Fibonacci

1. **Pick the Fibonacci numbers.** Find the smallest Fibonacci number that is at least the list length.
2. **Set up a split point.** Use two earlier Fibonacci numbers to choose where to check.
3. **Compare at the split.** If the target matches, you are done.
4. **Move to the matching side.** Shift to the left or right part, adjusting the Fibonacci numbers to match.
5. **Repeat until one item is left.** Finish with a final check, then report the result.

### Interpolation

1. **Estimate where the target is.** Use the target's value and the values at the ends to guess its position, like finding a word in a dictionary.
2. **Check the guessed spot.** Compare the value there with the target.
3. **Narrow the range.** If the target is smaller, search the left side of the guess. If bigger, search the right side.
4. **Repeat with the new range.** Make a new guess inside the smaller range.
5. **Report the result.** Return the position if found, or say it is not there.

### Meta Binary

> Will be added later...

## Techniques and Patterns

### Two Pointer

> Will be added later...

### Sublist

> Will be added later...
