## Why every valid placement is counted exactly once

At entry to `backtrack(row)`, the first `row` rows contain exactly one queen each, those queens do not attack each other, and the three arrays describe precisely the occupied columns and diagonals.

Initially, `row = 0` and all arrays are false, so the invariant holds. A candidate advances the recursion only if its column and both diagonal markers are free. Marking them adds one legal queen and preserves the invariant for the next row.

When `row == n`, the invariant guarantees a complete valid placement. Incrementing the count is therefore sound. On return, clearing exactly the markers added by the caller restores its original state. No earlier queen uses those markers because the new placement was legal.

For completeness, consider any valid board. Its queen in row 0 has some column examined by the first loop. After that choice, the queen in row 1 cannot conflict with it, so that candidate will also be examined and accepted. The same reasoning applies through the last row. Every valid board is reached.

Two different boards must differ in at least one row's column choice. Their paths through the recursion are different, so the same board cannot be counted twice. The recursion terminates because every descent increases `row` by one, and each call has a finite column loop.
