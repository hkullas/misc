# Big O Notation

## Simplification

- How to calculate: **Drop constants and smaller terms**
- Hardware-independent: **Counts operations or steps instead of wall-clock time**
- Time complexity: **Steps per runtime**
- Space complexity: **Extra memory used**

### Reading

- **Sequential steps: Additive;** two separate loops of size n add up to `O(n + n) = O(n)`
- **Nested steps: Multiplicative;** a loopf of size n inside a loop of size n multiplies to `O(n^2)`

## Growth Rates

- **O(1):** Constant
- **O(log n):** Logarithmic
- **O(sqrt n):** Sublinear
- **O(n):** Linear
- **O(n log n):** Linearithmic
- **O(n^2):** Quadratic
- **O(2^n):** Exponential
