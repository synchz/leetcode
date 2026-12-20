---
title: "LeetCode 219: Contains Duplicate II"
cover: cover.png
source: article.md
---

*Use a hash map to remember the most recent index of each value, then check whether a repeated value is still within the allowed distance.*

![Cover: LeetCode 219 Contains Duplicate II](assets/cover.png)

## The distance matters as much as the duplicate

A duplicate value does not automatically make the answer `true`. The two occurrences must also be close enough in the array.

For example, in `nums = [1, 2, 3, 1]` with `k = 3`, the value `1` appears at indices `0` and `3`. Their distance is exactly `3`, so the answer is `true`.

Now change `k` to `2`. The same array contains a duplicate, but the two occurrences are too far apart. The answer becomes `false`.

LeetCode 219 asks whether there are distinct indices `i` and `j` such that:

\[
nums[i] = nums[j] \quad \text{and} \quad |i-j| \leq k
\]

The constraints allow up to \(10^5\) elements, values from \(-10^9\) to \(10^9\), and \(k\) from `0` to \(10^5`. That makes checking every pair unnecessarily expensive. The important part is that we only need to compare the current occurrence with the closest previous occurrence of the same value. [Problem statement](https://leetcode.com/problems/contains-duplicate-ii/).

## Start with the direct approach

A straightforward solution checks each index against later indices no more than `k` positions away.

For every `i`, inspect `j` from `i + 1` through `min(n - 1, i + k)`. If `nums[i] == nums[j]`, return `true`.

This is easy to reason about, but it repeats comparisons. In the worst case, each element is compared with as many as `k` following elements. The time complexity is \(O(n \cdot \min(n,k))\), while auxiliary space is \(O(1)\).

With an array of 100,000 distinct values and a large `k`, the nested loops can perform billions of comparisons. We can avoid that repeated work by remembering where each value last appeared.

## Keep the latest index, not every index

Use a hash map whose key is an array value and whose value is the most recent index where that number appeared.

For each position `i`:

1. Look up `nums[i]` in the map.
2. If it exists, calculate `i - previousIndex`.
3. Return `true` when that distance is at most `k`.
4. Otherwise, store the current index for this value.

The map only needs the latest index. The array is scanned from left to right, so the latest earlier occurrence is always the closest earlier occurrence. Any older occurrence is farther away and cannot produce a better distance.

This is the key observation. We do not need a list of all positions for each number, and we do not need to scan backward through the array.

## Walk through the example

Consider:

```text
nums = [1, 2, 3, 1]
k = 3
```

The map starts empty.

| Index | Value | Map before lookup | Decision |
|---:|---:|---|---|
| 0 | 1 | `{}` | New value. Store `1 -> 0`. |
| 1 | 2 | `{1: 0}` | New value. Store `2 -> 1`. |
| 2 | 3 | `{1: 0, 2: 1}` | New value. Store `3 -> 2`. |
| 3 | 1 | `{1: 0, 2: 1, 3: 2}` | Previous index is `0`. Gap is `3`. Return `true`. |

At index `3`, the map tells us that `1` was last seen at index `0`.

\[
3 - 0 = 3 \leq k
\]

The condition is satisfied, so the function returns immediately. There is no reason to inspect the rest of the array.

![Animated walkthrough: the map records each latest index and detects the repeated value at distance three](assets/last-index-map-walkthrough.gif)

The static version below shows the same sequence if the reader cannot view the animation.

![Static walkthrough fallback: four array positions, the last-index map, and the successful distance check](assets/last-index-map-walkthrough.png)

## Kotlin implementation

The implementation uses `HashMap<Int, Int>`. Each key is an integer from the input array, and each value is the most recent index where that integer appeared.

```kotlin
// 219. Contains Duplicate II
// https://leetcode.com/problems/contains-duplicate-ii/
// Difficulty: Easy
// List: Top Interview 150
//
// Approach:
//   Store the last index where each value was seen in a map.
//   When a value shows up again, check if the gap to its last index is at most k.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun containsNearbyDuplicate(nums: IntArray, k: Int): Boolean {
        val lastIndex = HashMap<Int, Int>()
        for (i in nums.indices) {
            val previous = lastIndex[nums[i]]
            if (previous != null && i - previous <= k) return true
            lastIndex[nums[i]] = i
        }
        return false
    }
}
```

`lastIndex[nums[i]]` returns the stored index or `null` when the value has not appeared. The null check separates a first occurrence from a repeated value.

The distance check happens before the map is updated. That order matters: the map must contain an earlier index when we compare it with the current one. After the check fails, the current index replaces the old one.

Kotlin uses `Int` for both indices and `k`. The maximum array length is \(10^5\), so the subtraction is safely within the integer range.

## Python implementation

Python dictionaries provide the same mapping from value to most recent index.

```python
# 219. Contains Duplicate II
# https://leetcode.com/problems/contains-duplicate-ii/
# Difficulty: Easy
# List: Top Interview 150
#
# Approach:
#   Store the last index where each value was seen in a map.
#   When a value shows up again, check if the gap to its last index is at most k.
#
# Complexity: time O(n), space O(n)

from typing import List

class Solution:
    def containsNearbyDuplicate(self, nums: List[int], k: int) -> bool:
        last_index = {}
        for i, num in enumerate(nums):
            if num in last_index and i - last_index[num] <= k:
                return True
            last_index[num] = i
        return False
```

`enumerate(nums)` gives both the index and value during the scan. The expression `num in last_index` checks whether the key exists. Only then do we read its previous index and calculate the gap.

As in Kotlin, the update happens after the comparison. Replacing the stored index first would make the distance zero and could incorrectly treat the current element as its own duplicate.

## Why checking only the latest occurrence is correct

The map invariant is:

> Before processing index `i`, each value in the map points to its greatest index strictly less than `i`.

The invariant holds initially because the map is empty. When a value appears for the first time, its current index is inserted. When it appears again and the algorithm continues, the current index replaces its earlier index. Therefore, before the next iteration, the map again stores the latest processed position for every value.

Now suppose the current value at index `i` has appeared before. Let `p` be its latest previous index.

Every earlier occurrence `q` of that value satisfies:

\[
q \leq p < i
\]

Therefore:

\[
i-p \leq i-q
\]

The latest occurrence gives the smallest distance to the current index. If `i - p` is greater than `k`, every older occurrence is even farther away. There is no valid pair ending at `i`.

If `i - p` is at most `k`, the pair `(p, i)` satisfies both requirements: the indices are distinct, the values are equal, and the distance is within the limit. Returning `true` is correct.

If the scan finishes without finding such a pair, no valid pair exists. The function returns `false`.

## Complexity analysis

Let `n` be the number of elements in `nums` and `d` the number of distinct values encountered.

| Operation or resource | Cost |
|---|---:|
| Array traversal | \(O(n)\) |
| Hash map lookup per element | \(O(1)\) expected |
| Hash map update per element | \(O(1)\) expected |
| Total time | \(O(n)\) expected |
| Auxiliary space | \(O(d)\), bounded by \(O(n)\) |

Each element is visited once. Each iteration performs a constant number of expected-time hash map operations. This gives expected \(O(n)\) time.

The space complexity is \(O(d)\), because the map has one entry per distinct value seen. In the worst case, every value is different, so the map holds `n` entries and uses \(O(n)\) auxiliary space.

Hash map operations are expected constant time, not a strict worst-case guarantee for every possible hash distribution. The \(O(n)\) time claim relies on normal hash table behavior.

## Edge cases worth checking

| Input | `k` | Output | Reason |
|---|---:|---|---|
| `[1]` | 1 | `false` | There is only one index. |
| `[1, 1]` | 0 | `false` | Distinct indices cannot have distance zero. |
| `[1, 1]` | 1 | `true` | The repeated values are adjacent. |
| `[1, 2, 1]` | 2 | `true` | The repeated value is exactly two positions away. |
| `[1, 2, 1]` | 1 | `false` | The gap is greater than the allowed distance. |
| `[1, 2, 3, 1, 1]` | 1 | `true` | The last two values form a valid pair. |

The `k = 0` case is useful because it exposes a common mistake. The current element must not count as a duplicate of itself. The map lookup occurs before the update, and the condition requires an earlier stored index. Since the array index always increases, the gap between a current index and a previous index is positive. It can never be at most zero.

Another common mistake is using `< k` instead of `<= k`. The problem says *at most* `k`, so a pair exactly `k` positions apart is valid.

## Could a sliding window use less memory?

Yes. A second valid approach keeps a hash set containing only the values in the previous `k` positions. Before checking the current value, remove the element that has moved outside that window. If the current value is already in the set, a nearby duplicate exists.

That approach also takes expected \(O(n)\) time and uses \(O(\min(n,k))\) auxiliary space. It can use less memory when `k` is small.

The map solution is still my preferred implementation here. It is compact, does not need a separate left pointer or removal bookkeeping, and its correctness follows directly from the closest-previous-occurrence property. The trade-off is that the map can retain entries for values seen long ago, even though those values can no longer match a future occurrence within `k`.

## A useful rule for similar problems

When a problem asks whether a repeated value occurs within a distance limit, ask which previous occurrence gives the smallest distance to the current position. For a left-to-right scan, that is the most recent occurrence.

This pattern appears in problems involving nearby duplicates, recent events, and distance-bounded matching. The map stores only the state needed to answer the next query.

The detail to remember during implementation is the update order: **check the previous index first, then store the current one.**

## References

- [LeetCode 219: Contains Duplicate II](https://leetcode.com/problems/contains-duplicate-ii/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0219-contains-duplicate-ii.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0219-contains-duplicate-ii.py)
- [Hash table](https://en.wikipedia.org/wiki/Hash_table)
