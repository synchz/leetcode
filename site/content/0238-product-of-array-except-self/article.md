---
title: "LeetCode 238: Product of Array Except Self with Prefix and Suffix Products"
cover: lc238-cover.png
source: PAGES-LC-0238-article.md
---

The obvious shortcut for this problem is to multiply all the numbers and divide by the current element. That fails when the current element is zero, and LeetCode rules out division altogether. Instead, we can reuse the output array to store partial products and complete them in a second pass.

## What the problem asks

Given an integer array `nums`, produce an equally sized array `result`. At index `i`, multiply every input element whose index is different from `i`.

Consider `nums = [2, 3, 0, 4]`. The expected result is `[0, 0, 24, 0]`. Only the position containing zero has a nonzero result, because it is the only position where zero is excluded.

[LeetCode 238](https://leetcode.com/problems/product-of-array-except-self/) is a Medium problem. The constraints are:

- The input has between 2 and 100,000 elements, inclusive.
- Each element is between -30 and 30, inclusive.
- Every prefix, suffix, and required output product fits in a signed 32-bit integer.
- The solution must run in linear time without division. The follow-up asks for constant extra space when the required output array is excluded.

## Why calculating every product separately is too expensive

For each index, a direct solution could start with an accumulator of 1 and scan the entire array, skipping that index. For `n` elements, that repeats the scan `n` times and multiplies `n - 1` values per result. It takes O(n²) time and O(1) auxiliary space, assuming fixed-cost arithmetic, plus O(n) space for the output.

Notice that the products for neighboring positions contain many of the same factors. In our example, the product to the left of index 2 is `2 * 3 = 6`. When we move to index 3, we already know that part of the product. We only need to multiply it by `nums[2]`.

A division-based approach would also need special handling for zeros. Even with that handling, it would violate the problem's no-division requirement.

## Deriving the two-pass solution

For any index `i`, split the required factors into two groups:

- `prefix[i]`: product of elements strictly before index `i`.
- `suffixProduct(i)`: product of elements strictly after index `i`.

Then `result[i] = prefix[i] * suffixProduct(i)`. An empty group has product 1, the multiplicative identity. This is why the first prefix and the last suffix are both 1.

We could precompute both groups in two separate arrays, then multiply corresponding entries. That would take O(n) time and O(n) auxiliary space. But once a left product has been stored in the output array, there is no need to retain a separate copy.

First, build the exclusive prefix products directly in `result`:

```text
result[0] = 1
result[i] = result[i - 1] * nums[i - 1]
```

Next, traverse the input from right to left with one scalar, `suffix`, initialized to 1. Multiply the current result by `suffix` before including `nums[i]` in that scalar.

```text
result[i] = result[i] * suffix
suffix = suffix * nums[i]
```

The order is important. Updating `suffix` before writing the result would include the element we are supposed to exclude.

## Walking through an input containing zero

Use the same example throughout: `nums = [2, 3, 0, 4]`.

### Pass 1: store exclusive prefix products

The table uses a blank entry for a position whose prefix has not yet been computed. Kotlin initially allocates zero-filled storage, while Python initializes all entries to 1. These initial values do not matter until their positions are assigned.

| Step | Prefix calculation | result |
|---|---|---|
| Initialize | result[0] = 1 | [1, _, _, _] |
| i = 1 | 1 * 2 = 2 | [1, 2, _, _] |
| i = 2 | 2 * 3 = 6 | [1, 2, 6, _] |
| i = 3 | 6 * 0 = 0 | [1, 2, 6, 0] |

Before the second pass, `result[2]` is 6 even though `nums[2]` is zero. That is exactly what we need: the prefix excludes the current index.

### Pass 2: multiply by the exclusive suffix

Initialize `suffix = 1` and start at index 3. Each row shows the accumulator before and after the update.

| i | suffix before | Write to result[i] | suffix after | result |
|---|---:|---|---:|---|
| 3 | 1 | 0 * 1 = 0 | 4 | [1, 2, 6, 0] |
| 2 | 4 | 6 * 4 = 24 | 0 | [1, 2, 24, 0] |
| 1 | 0 | 2 * 0 = 0 | 0 | [1, 0, 24, 0] |
| 0 | 0 | 1 * 0 = 0 | 0 | [0, 0, 24, 0] |

At index 2, predict what happens if we multiply `suffix` by 0 before writing `result[2]`. We would get 0 instead of 24. The accumulator must represent only elements to the right until the answer for that index is complete.

![Animated flowchart of both passes over 2, 3, 0, 4. The prefix array becomes 1, 2, 6, 0, then the reverse pass produces 0, 0, 24, 0.](assets/lc238-operation-flow.gif)

*The forward pass stores products to the left. The reverse pass uses the current suffix to complete each result before updating the accumulator.*

## Kotlin implementation

```kotlin
class Solution {
    fun productExceptSelf(nums: IntArray): IntArray {
        val n = nums.size
        val result = IntArray(n)
        result[0] = 1
        for (i in 1 until n) {
            result[i] = result[i - 1] * nums[i - 1]
        }
        var suffix = 1
        for (i in n - 1 downTo 0) {
            result[i] = result[i] * suffix
            suffix *= nums[i]
        }
        return result
    }
}
```

The first loop starts at 1 because `result[0]` already represents the empty prefix. `1 until n` excludes the upper bound, and `n - 1 downTo 0` includes index 0.

Kotlin's `IntArray` stores primitive integers without requiring a boxed collection for the result. The problem's numeric guarantees keep all products in this implementation within the signed 32-bit range. If the same algorithm were reused with unconstrained inputs, overflow would need explicit handling.

## Python implementation

```python
class Solution:
    def productExceptSelf(self, nums: list[int]) -> list[int]:
        n = len(nums)
        result = [1] * n
        for i in range(1, n):
            result[i] = result[i - 1] * nums[i - 1]
        suffix = 1
        for i in range(n - 1, -1, -1):
            result[i] *= suffix
            suffix *= nums[i]
        return result
```

Python's `range(n - 1, -1, -1)` stops before -1, so index 0 is processed. The output allocation uses O(n) space, and Python integers can grow beyond 32 bits if the problem constraints are removed. Under the stated bounds, the values remain small enough for the same linear-time analysis.

Neither implementation changes `nums`.

## Why the algorithm is correct

The first pass maintains this invariant: after writing `result[i]`, it equals the product of `nums[0]` through `nums[i - 1]`.

The base case is `i = 0`, where the product of no elements is 1. If the invariant holds at index `i - 1`, multiplying that stored product by `nums[i - 1]` extends it by exactly one element. Therefore, it also holds at index `i`.

At the start of each reverse-pass iteration, two conditions hold:

- `suffix` is the product of all elements strictly to the right of `i`.
- `result[i]` still contains the product of all elements strictly to the left of `i`; positions to its right already contain their final answers.

Initially, `i = n - 1` and `suffix = 1`, so the first condition holds. The second follows from the completed prefix pass.

Multiplying `result[i]` by `suffix` combines the two disjoint sets of factors and excludes only `nums[i]`. Multiplying `suffix` by `nums[i]` then prepares it for the next index, `i - 1`. The invariant is preserved.

The loops advance toward fixed bounds and terminate after processing every index. Consequently, every entry is the required product, including those affected by zero or negative values.

## Time and space complexity

Let `n` be the length of `nums`. Under the problem's bounded-integer assumptions:

| Approach | Time | Auxiliary space | Required output space |
|---|---|---|---|
| Recompute product at each index | O(n²) | O(1) | O(n) |
| Separate prefix and suffix arrays | O(n) | O(n) | O(n) |
| Output array plus running suffix | O(n) | O(1) | O(n) |

The optimized implementation allocates `n` output entries, performs `n - 1` prefix iterations and `n` suffix iterations. Each iteration uses a constant number of arithmetic operations and array accesses. There is no sorting, copying of the input or nested traversal.

The time bound is deterministic, including the worst case. The total additional storage, including the returned array, is O(n). Only the loop indices, `n` and the running suffix are stored separately, which is why the auxiliary-space bound is O(1).

## Edge cases worth checking

| Input | Expected output | What it checks |
|---|---|---|
| [1, 2, 3, 4] | [24, 12, 8, 6] | Ordinary positive factors |
| [-1, 1, 0, -3, 3] | [0, 0, 9, 0, 0] | A single zero with negative factors |
| [0, 2, 0, 4] | [0, 0, 0, 0] | Multiple zeros |
| [-2, 3] | [3, -2] | Smallest valid input |
| [-2, -3, -4] | [12, 8, 6] | Negative signs |
| [1, 1, 1] | [1, 1, 1] | Identity values |
| [0, 0] | [0, 0] | Only zeros |

A common mistake is using an inclusive prefix or including the current value in the running suffix too early. Both violate the exclusion rule. A separate zero-counting branch is unnecessary because multiplication already gives the correct behavior for zero.

For an interview follow-up, I would keep the two-array version as a stepping stone to explain the idea, then reuse the output once the invariants are clear. If the input is read-only but may be scanned more than once, this solution still works. If only a single forward traversal is allowed, the right-hand factors are not yet available; the same two-pass implementation cannot be used unchanged.

## Problem and source code

- [Official problem: LeetCode 238](https://leetcode.com/problems/product-of-array-except-self/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0238-product-of-array-except-self.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0238-product-of-array-except-self.py)

The implementations are from the [synchz/leetcode repository](https://github.com/synchz/leetcode), copyright 2026 synchz, under the [MIT License](https://github.com/synchz/leetcode/blob/main/LICENSE). The accompanying diagrams are explanatory traces of the algorithm.
