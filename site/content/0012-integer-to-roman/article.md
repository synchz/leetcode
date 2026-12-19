---
title: "LeetCode 12: Integer to Roman with a Greedy Denomination Table"
cover: lc12-cover.png
source: article.md
---

The input is a decimal integer, but the output must follow a restricted set of Roman numeral forms. The useful decision is to treat subtractive pairs such as `CM` and `IV` as complete denominations. Once those pairs are in the same descending table as `M`, `D`, and `X`, the conversion is a straightforward greedy scan.

## Problem statement

Given an integer `num`, return its Roman numeral representation.

For example:

```text
Input:  num = 1994
Output: "MCMXCIV"
```

The problem is LeetCode 12, **Integer to Roman**, rated Medium and included in Top Interview 150. The input constraint is:

```text
1 <= num <= 3999
```

The output uses seven base symbols:

| Symbol | Value |
|---|---:|
| `I` | 1 |
| `V` | 5 |
| `X` | 10 |
| `L` | 50 |
| `C` | 100 |
| `D` | 500 |
| `M` | 1000 |

Roman numerals are written from larger values to smaller values, with six allowed subtractive forms. `IV`, for example, represents 4 by placing `I` before `V`. The same rule gives `IX`, `XL`, `XC`, `CD`, and `CM`.

The decimal-place rule matters. The number 49 is `XLIX`, not `IL`. Roman numerals do not permit arbitrary subtraction between any two symbols.

## Why a direct digit-by-digit solution needs special cases

Because the input is bounded by 3999, one possible implementation is to split it into thousands, hundreds, tens, and ones. Each digit position can then select from a lookup table. That approach is valid, but it introduces four separate tables or branches and makes the subtractive forms part of each place-value lookup.

There is a simpler representation. Instead of treating `CM` as a special case for the hundreds digit, store it as a denomination worth 900. Do the same for all six subtractive pairs. The conversion then uses one ordered list for every input.

The implementation below uses this descending table:

| Value | Symbol | Meaning |
|---:|:---:|---|
| 1000 | `M` | one thousand |
| 900 | `CM` | one hundred before one thousand |
| 500 | `D` | five hundred |
| 400 | `CD` | one hundred before five hundred |
| 100 | `C` | one hundred |
| 90 | `XC` | ten before one hundred |
| 50 | `L` | fifty |
| 40 | `XL` | ten before fifty |
| 10 | `X` | ten |
| 9 | `IX` | one before ten |
| 5 | `V` | five |
| 4 | `IV` | one before five |
| 1 | `I` | one |

The order is part of the algorithm. Every denomination is considered only after all larger denominations have had a chance to consume the remainder.

## Greedy decision

For each `(value, symbol)` pair:

1. While the remaining number is at least `value`, append `symbol`.
2. Subtract `value` from the remainder.
3. Move to the next smaller denomination.

The `while` is important. It allows `M` to be appended three times for 3000, or `C` to be appended three times for 300, without needing separate cases. The subtractive forms stop a base symbol from appearing four times in a row.

A denomination is appended only when it fits completely. Since the table is descending, taking the largest available denomination cannot make the remaining amount negative.

![Animated greedy execution for num = 1994. The flow highlights each denomination check and shows the remainder and output changing until MCMXCIV is returned.](assets/lc12-operation-flow.gif)

*The active denomination is tested against the current remainder. A successful check appends its complete Roman symbol and subtracts its value. Smaller denominations are skipped when they no longer fit.*

## Walkthrough: 1994 becomes MCMXCIV

Start with:

```text
remaining = 1994
result = ""
```

The table is scanned from 1000 down to 1. The trace includes skipped entries because those comparisons are still part of the implementation.

| Value | Symbol | Remainder before | Decision | Remainder after | Output |
|---:|:---:|---:|---|---:|---|
| 1000 | `M` | 1994 | append `M` | 994 | `M` |
| 900 | `CM` | 994 | append `CM` | 94 | `MCM` |
| 500 | `D` | 94 | skip | 94 | `MCM` |
| 400 | `CD` | 94 | skip | 94 | `MCM` |
| 100 | `C` | 94 | skip | 94 | `MCM` |
| 90 | `XC` | 94 | append `XC` | 4 | `MCMXC` |
| 50 | `L` | 4 | skip | 4 | `MCMXC` |
| 40 | `XL` | 4 | skip | 4 | `MCMXC` |
| 10 | `X` | 4 | skip | 4 | `MCMXC` |
| 9 | `IX` | 4 | skip | 4 | `MCMXC` |
| 5 | `V` | 4 | skip | 4 | `MCMXC` |
| 4 | `IV` | 4 | append `IV` | 0 | `MCMXCIV` |
| 1 | `I` | 0 | skip | 0 | `MCMXCIV` |

The useful transitions are:

```text
1994 - 1000 = 994       append M
 994 -  900 =  94       append CM
  94 -   90 =   4       append XC
   4 -    4 =   0       append IV
```

At this point the remainder is zero. Every later denomination is smaller than or equal to zero only in the sense that the loop checks them; none is appended. The output is `MCMXCIV`.

The static trace below preserves the complete decision sequence if an animated image cannot play.

![Static flowchart and denomination trace for 1994, including every skipped value and the final MCMXCIV output.](assets/lc12-flow-trace.png)

*Only four denominations contribute to 1994. The other nine checks leave the remainder and output unchanged.*

## Kotlin solution

The Kotlin implementation uses the supplied `IntArray`, symbol array, and `StringBuilder`:

```kotlin
class Solution {
    fun intToRoman(num: Int): String {
        val values = intArrayOf(1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1)
        val symbols = arrayOf("M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I")
        var n = num
        val sb = StringBuilder()
        for (i in values.indices) {
            while (n >= values[i]) {
                sb.append(symbols[i])
                n -= values[i]
            }
        }
        return sb.toString()
    }
}
```

`n` is a working copy of the input. The method does not need to preserve the original value after conversion, so decrementing `n` keeps the state small and makes each greedy choice explicit.

`values` and `symbols` share the same index. `values[i]` determines whether a denomination fits, while `symbols[i]` supplies the exact one- or two-character representation. The arrays are ordered together, so a mismatch between their positions would produce an incorrect numeral.

`StringBuilder` is appropriate because the result is assembled incrementally. Each successful iteration appends one complete symbol, then subtracts the corresponding numeric value.

## Python solution

The Python implementation follows the same decisions. It collects symbol fragments in a list and joins them once:

```python
class Solution:
    def intToRoman(self, num: int) -> str:
        values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
        symbols = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"]
        result = []
        for value, symbol in zip(values, symbols):
            while num >= value:
                result.append(symbol)
                num -= value
        return "".join(result)
```

`zip(values, symbols)` pairs each denomination with its representation. The `while` loop is identical in meaning to the Kotlin loop. Appending fragments to a list avoids repeatedly creating a new immutable string during the conversion. `"".join(result)` creates the final string after all decisions have been made.

Both methods intentionally keep the same denomination order and update order. The symbol is appended before its value is subtracted, so the output and remainder always describe the same completed choice.

## Why the greedy choice is correct

The Roman numeral rules define a canonical representation using the 13 denominations in the table. The table is not an arbitrary coin system. Its entries encode the permitted representation of each decimal digit.

For any one place value, a digit from 0 through 3 uses that many copies of its base symbol. A digit of 4 uses the subtractive pair, 5 uses the five-symbol, 6 through 8 use the five-symbol followed by one to three base symbols, and 9 uses the next subtractive pair. The same pattern applies at the ones, tens, and hundreds places. The thousands place uses up to three `M` symbols because the input stops at 3999.

Scanning the table in descending order emits exactly those place-value components. For example, after `CM` consumes 900 from 1994, the remainder is 94. The 500, 400, and 100 entries cannot contribute; `XC` then consumes 90, leaving 4 for `IV`. The greedy order therefore follows the canonical decimal-place rules rather than allowing arbitrary subtraction.

More formally, maintain this numeric invariant before and after each successful append:

```text
original input = numeric value of result + remaining
```

Initially, the result is empty and the remainder equals the input, so the invariant holds. When a symbol worth `value` is appended, its numeric value increases by `value` and the remainder decreases by exactly `value`. The sum is unchanged.

The table contains a denomination for every canonical Roman choice, including the six subtractive cases. Once the remainder reaches zero, the invariant says that the accumulated symbols represent the original input. Because the greedy choices follow the canonical largest-first rule, the resulting numeral is the required representation.

## Termination

The outer `for` loop visits each of the 13 denominations once. Inside a denomination, every iteration of the `while` loop subtracts a positive value from `n`. Therefore, the remainder strictly decreases whenever the loop body runs.

The input is positive and bounded. The denomination `I = 1` is last, so any remaining positive amount is consumed there. The algorithm terminates with `n = 0`.

## Complexity

Let:

- `m` be the number of denomination entries, which is 13 here.
- `k` be the number of Roman symbols emitted.

The outer loop performs `m` denomination checks. Across all inner loops, exactly `k` symbols are appended and `k` subtractions are performed.

| Measure | Bound | Reason |
|---|---|---|
| Time | `O(m + k)` | Each denomination is visited once; each emitted symbol causes one append and subtraction. |
| Output storage | `O(k)` | The Roman numeral contains `k` characters. |
| Auxiliary storage | `O(1)` for fixed table | The denomination and symbol tables have fixed size. |
| Python fragment storage | `O(k)` | The list temporarily stores the emitted symbol fragments before joining. |

For this problem, `m = 13` and `1 <= num <= 3999`. A valid numeral contains at most 15 symbols: three `M` characters, followed by at most four characters for each of the hundreds, tens, and ones places. Consequently, both the number of loop iterations and output length have fixed upper bounds. Under the official constraints, the implementation is `O(1)` time and `O(1)` total bounded storage. The `O(k)` description is more useful if the same pattern is generalized to a larger numeral system or a larger output range.

The output buffer is not auxiliary working state. Kotlin's `StringBuilder` stores the output as it is built. Python's list stores fragments before the final joined string, so it is additional `O(k)` temporary storage even though the final output is also `O(k)`.

## Edge cases

| Input | Output | What it checks |
|---:|---|---|
| `1` | `I` | Smallest valid input |
| `3` | `III` | Repeated additive symbol |
| `4` | `IV` | Smallest subtractive pair |
| `9` | `IX` | The second subtractive pair |
| `40` | `XL` | Tens-place subtraction |
| `90` | `XC` | Tens-place subtraction |
| `400` | `CD` | Hundreds-place subtraction |
| `900` | `CM` | Hundreds-place subtraction |
| `58` | `LVIII` | Mixed additive symbols |
| `1994` | `MCMXCIV` | Multiple subtractive forms |
| `3749` | `MMMDCCXLIX` | Official example with repeated thousands |
| `3999` | `MMMCMXCIX` | Maximum input |

A common mistake is to use only the seven single-character symbols. That leads to invalid outputs such as `DCCCC` for 900 or `IIII` for 4. Including the subtractive pairs in the table prevents those forms from being emitted.

Another mistake is to add a generic rule that subtracts any smaller symbol from a larger one. The Roman system used by this problem permits only the six listed pairs. In particular, 49 must be decomposed as 40 plus 9, producing `XLIX`, rather than using `IL`.

The `while` condition must be `remaining >= value`, not `remaining > value`. Equality is exactly the case where the denomination should be emitted. If the input is 4, the `IV` entry must be selected.

## A useful interview follow-up

Since the input is limited to 3999, a four-place lookup table is another reasonable implementation. It extracts the thousands, hundreds, tens, and ones digits and indexes a precomputed representation for each place. That approach has a fixed number of lookups and can be easy to inspect.

I prefer the denomination table for this version because the six subtractive rules are represented as data rather than duplicated across place-specific branches. The trade-off is that the code relies on the values and symbols arrays remaining aligned. A small data class or list of pairs could make that relationship more explicit in a larger codebase, although it would not improve this fixed-size LeetCode solution.

## Problem and source code

- [LeetCode 12. Integer to Roman](https://leetcode.com/problems/integer-to-roman/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0012-integer-to-roman.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0012-integer-to-roman.py)
- [Repository MIT license](https://github.com/synchz/leetcode/blob/main/LICENSE)

The problem statement is attributed to LeetCode. The explanation and worked trace are written independently. The supplied Kotlin and Python implementations are reproduced without functional changes. Their source files and the repository MIT license are included in the package.
