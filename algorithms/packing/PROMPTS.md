# Prompts

These are the initial guidelines from AI on how to create these algorithms.

In some cases follow-up questions were asked which are not listed here, though some other information (e.g. some formulas) can be listed here even though they were not part of the initial guideline.

## Repetition

### Run-Length Encoding

1. **Read the first item.** Note the value and start a count at one.
2. **Look at the next item.** If it matches the current value, add one to the count.
3. **Write out a run.** When the value changes, write the count and the value, then start a new count.
4. **Keep going to the end.** Repeat until every item has been counted.
5. **Write the last run.** Output the final count and value.

## Entropy

### Shannon-Fano Coding

1. **Count how often each symbol appears.** Sort the symbols from most to least frequent.
2. **Split the list in two.** Divide the sorted symbols into two groups with roughly equal total frequency.
3. **Give each group a bit.** Assign 0 to the first group and 1 to the second.
4. **Repeat on each group.** Split each group again the same way, adding another bit to each code.
5. **Stop at single symbols.** Each symbol's code is the sequence of bits collected on its path.

### Huffman Coding

1. **Count how often each symbol appears.** Make a small tree node for each symbol holding its count.
2. **Pick the two smallest nodes.** Find the two nodes with the lowest counts.
3. **Join them under a parent.** Create a new node whose count is the sum of the two.
4. **Repeat until one tree is left.** Keep merging the two smallest nodes.
5. **Read the codes from the tree.** Going left adds a 0 and going right adds a 1. Frequent symbols end up with shorter codes.

## Dictionary

### Lempel-Ziv-Welch (LZW)

> Will be added later...

## Predictive

### Delta Encoding

> Will be added later...

## Universal Variable-Length Integer

### Elias Gamma Coding

> Will be added later...

## Fixed-Width

### Bit Packing

> Will be added later...
