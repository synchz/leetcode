---
title: "LeetCode 128: Longest Consecutive Sequence"
cover: cover.png
source: article.md
---

**Difficulty:** Medium  
**Study list:** Top Interview 150  
**Pattern:** Hash set, sequence boundaries  
**Expected complexity:** O(n) time and O(n) auxiliary space

[Problem statement on LeetCode](https://leetcode.com/problems/longest-consecutive-sequence/)

## The decision that makes this linear

Given an unsorted array of integers, return the length of the longest run of consecutive values. The values do not need to be adjacent in the input array, and duplicates do not extend a run.

For example:

```text
Input:  [100, 4, 200, 1, 3, 2]
Output: 4

The longest consecutive run is 1, 2, 3, 4.
```

The constraint that shapes the solution is the required O(n) time complexity. Sorting would make the problem straightforward, but sorting costs O(n log n). The useful observation is that a number can begin a consecutive run only when its predecessor is absent.

Put every value in a hash set. For each distinct value `num`, check whether `num - 1` exists. If it does, skip the value because an earlier number owns that run. If it does not, count upward while `current + 1` exists.

This gives each maximal consecutive run exactly one starting point.

![Cover: Longest Consecutive Sequence, sequence boundary idea](assets/cover.png)

## Why sorting is not the target approach

A sorting solution orders the values and scans adjacent entries, ignoring duplicates and resetting the current streak when a gap appears. Its time complexity is O(n log n), dominated by sorting. It is a useful baseline, and it is often the simplest solution when the input is small or sorted output is needed elsewhere.

The O(n) requirement changes the data structure choice. We need fast membership checks, not an ordered collection. A hash set answers whether a predecessor or successor is present without sorting the entire input.

A set also removes duplicates. The input `[1, 2, 2, 3]` represents the same consecutive values as `[1, 2, 3]`, so deduplication is exactly what the problem needs.

## The algorithm

Let `seen` contain all distinct input values.

For each `num` in `seen`:

1. If `num - 1` is present, do nothing. `num` is inside a run whose start is smaller.
2. Otherwise, initialize `current = num` and `length = 1`.
3. While `current + 1` is present, advance `current` and increment `length`.
4. Update the global maximum.

The outer loop visits each distinct value. The inner loop runs only for sequence starts.

```text
seen = set(nums)
best = 0

for num in seen:
    if num - 1 is absent from seen:
        current = num
        length = 1

        while current + 1 is present in seen:
            current += 1
            length += 1

        best = max(best, length)

return best
```

The predecessor check is the key. Without it, starting a forward scan from every value in a long run would repeat work. With it, the run `1, 2, 3, 4` is traversed only from `1`.

## Worked example

Consider:

```text
nums = [100, 4, 200, 1, 3, 2, 2]
seen = {1, 2, 3, 4, 100, 200}
```

The set contains six values because the duplicate `2` is stored once.

| Candidate | Predecessor | Decision | Run length |
|---:|---:|---|---:|
| 100 | 99 absent | Start and count 100 | 1 |
| 200 | 199 absent | Start and count 200 | 1 |
| 1 | 0 absent | Start and count 1, 2, 3, 4 | 4 |
| 2 | 1 present | Skip, already covered | - |
| 3 | 2 present | Skip, already covered | - |
| 4 | 3 present | Skip, already covered | - |

The iteration order of a hash set is not a contract. A runtime may examine these values in another order. That does not change the result: each run has one minimum value, and only that value passes the predecessor test.

The GIF below follows one valid trace. It builds the set, rejects `100` and `200` as one-element runs, then expands the run beginning at `1`.

![Animated trace of the set membership checks and sequence expansion](assets/longest-consecutive-flow.gif)

If a platform does not play animated images, use the static trace:

![Static fallback trace for Longest Consecutive Sequence](assets/longest-consecutive-flow-fallback.png)

## Kotlin solution

Source: [`kotlin/0128-longest-consecutive-sequence.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0128-longest-consecutive-sequence.kt)

```kotlin
class Solution {
    fun longestConsecutive(nums: IntArray): Int {
        val seen = nums.toHashSet()
        var best = 0
        for (num in seen) {
            if (!seen.contains(num - 1)) {
                var current = num
                var length = 1
                while (seen.contains(current + 1)) {
                    current++
                    length++
                }
                if (length > best) best = length
            }
        }
        return best
    }
}
```

`toHashSet()` constructs the membership index and removes duplicates. The outer loop iterates over distinct values, which is sufficient because duplicate occurrences cannot change a consecutive run.

`!seen.contains(num - 1)` identifies the only candidate that should begin a run. The inner loop advances one integer at a time, checking whether the next value exists. `best` is updated after the run ends, so it stores the longest complete run found so far.

The implementation uses `Int`. The problem constraints keep values within the range where checking `num - 1` and `current + 1` does not overflow a 32-bit signed integer.

## Python solution

Source: [`python/0128-longest-consecutive-sequence.py`](https://github.com/synchz/leetcode/blob/main/python/0128-longest-consecutive-sequence.py)

```python
from typing import List

class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        seen = set(nums)
        best = 0
        for num in seen:
            if num - 1 not in seen:
                current = num
                length = 1
                while current + 1 in seen:
                    current += 1
                    length += 1
                best = max(best, length)
        return best
```

Python's `set(nums)` has the same role as Kotlin's `toHashSet()`. The membership expressions `num - 1 not in seen` and `current + 1 in seen` are expected O(1) operations.

The `max` call updates the best result after a run has been fully counted. The algorithm does not depend on the order in which Python iterates over the set.

## Correctness

We can reason about the algorithm using maximal consecutive runs.

A maximal consecutive run is a set of values `{s, s + 1, ..., e}` where every value between `s` and `e` exists in `seen`, while `s - 1` and `e + 1` do not.

**Every run is counted.** Its smallest value `s` is in `seen`, and `s - 1` is not. Therefore, the outer loop eventually processes `s` and starts the inner loop. Since every value from `s` through `e` exists, the loop advances through all of them. It stops at `e` because `e + 1` is absent. The recorded length is exactly `e - s + 1`.

**No run is counted from an interior value.** For any value `x` in the run where `x > s`, its predecessor `x - 1` exists. The outer-loop condition fails, so the algorithm skips it. Consequently, the run is expanded only from `s`.

Since every maximal run is counted once and the algorithm takes the maximum recorded length, `best` is the length of the longest consecutive run.

The algorithm terminates because the inner loop strictly increments `current`, and it can do so only while the next integer belongs to the finite set `seen`.

## Complexity analysis

Let `n` be the number of input elements and `m` the number of distinct values, where `m <= n`.

| Operation | Expected time |
|---|---:|
| Build `seen` | O(n) |
| Outer iteration | O(m) |
| Predecessor membership checks | O(m) |
| All successor scans combined | O(m) |
| Update the maximum | O(m) |
| **Total** | **O(n + m) = O(n)** |

The successor scans are linear in aggregate, not O(m²). Every value can be reached by the inner loop only from the smallest value of its maximal run. Interior values are skipped by the predecessor check in the outer loop. Across all runs, the inner loops therefore visit at most `m` values in total.

The hash set uses O(m) auxiliary space. The algorithm uses O(1) additional scalar state. Since `m <= n`, the overall auxiliary space complexity is O(n).

These are expected hash-table bounds. A hash set provides expected constant-time membership operations; pathological collision behavior can degrade individual operations. The usual interview complexity for this solution is expected O(n) time and O(n) space.

## Edge cases

| Input | Output | Reason |
|---|---:|---|
| `[]` | 0 | The set and outer loop are empty. |
| `[7]` | 1 | One value forms a run of length one. |
| `[1, 2, 0, 1]` | 3 | Duplicates do not extend the run `0, 1, 2`. |
| `[9, 1, 4, 7, 3, -1, 0, 5, 8, -2, 6]` | 7 | The longest run is `-2` through `4`. |
| `[5, 4, 3, 2, 1]` | 5 | Input order is irrelevant. |
| `[10, 30, 20]` | 1 | No values are consecutive. |

A useful boundary case is a long run in reverse input order. The set discards input ordering, and the predecessor condition still identifies the minimum value. The result is unchanged.

## Common mistakes

**Starting from every value.** If every value starts a forward scan, a run of length `m` can be scanned from each of its `m` members. That produces quadratic work for a single long run. Always check the predecessor first.

**Sorting and claiming O(n).** Sorting is O(n log n). It may be a reasonable alternative if the requirement allows it, but it does not meet the linear-time target.

**Counting duplicates.** A repeated number is not a new consecutive value. Building a set naturally removes duplicates before the scan.

**Assuming set iteration order.** A hash set does not promise sorted iteration. Correctness comes from membership and the unique start condition, not traversal order.

**Using a list for membership.** Replacing `seen` with a list makes each membership check O(n) in the worst case. The repeated lookups can push the algorithm toward O(n²).

## Trade-offs and follow-up questions

A sorting solution is easier to explain and avoids hash-table behavior, but it costs O(n log n) time. The hash-set solution uses additional memory to meet the expected O(n) time requirement. That is a good trade when the input is unsorted and the result is only a length.

If the input is already sorted, a single pass can solve the problem without a hash set. If the task changes to return the actual sequence, retain its start and end values when a longer run is found, then materialize the range at the end. If values arrive as a stream and cannot be retained, this exact set-based approach no longer applies directly because a newly arriving value can connect two previously separate runs.

The main interview signal is the boundary check. When a problem asks for consecutive values in an unsorted collection, ask whether the collection needs ordering or only membership. If only membership is needed, a hash set may remove the sorting cost.

## References

- [LeetCode 128: Longest Consecutive Sequence](https://leetcode.com/problems/longest-consecutive-sequence/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0128-longest-consecutive-sequence.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0128-longest-consecutive-sequence.py)

---

*The code listings above match the repository files linked in the references. Complexity describes expected hash-set behavior.*
