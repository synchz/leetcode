---
title: "LeetCode 56: Merge Intervals"
cover: cover.png
source: article.md
---

**Medium · Top Interview 150 · Sorting · Greedy scan**

> Sort intervals by their start, then keep extending the last output interval while the next range touches or overlaps it.

[Problem statement on LeetCode](https://leetcode.com/problems/merge-intervals/)

![Merge Intervals cover](assets/cover.png)

## The problem

You receive an array of intervals. Each interval is a pair `[start, end]`. Return a collection of intervals that covers exactly the same points, with every overlapping pair combined.

For example:

```text
Input:  [[1,3],[2,6],[8,10],[15,18]]
Output: [[1,6],[8,10],[15,18]]
```

`[1,3]` and `[2,6]` overlap, so their union is `[1,6]`. The remaining intervals are separated by gaps and stay independent. The official constraints allow up to `10^4` intervals, each satisfying `0 <= start <= end <= 10^4`. The input is non-empty. [LeetCode 56](https://leetcode.com/problems/merge-intervals/)

There is one boundary detail worth keeping visible: `[1,4]` and `[4,5]` overlap because they share the point `4`. The condition for starting a new output interval is therefore `lastEnd < currentStart`, not `lastEnd <= currentStart`.

## Why sorting changes the problem

A direct approach could compare every interval with every other interval, merge a pair, and repeat until no overlap remains. The difficulty is that merging can create a larger interval that overlaps an interval you already considered. You then need another pass, and the order of those operations becomes awkward. A straightforward repeated-pair strategy can take quadratic time.

Sorting removes that uncertainty. Once intervals are ordered by increasing start, a later interval cannot begin to the left of the current one. If it does not overlap the last merged interval, it cannot overlap an earlier merged interval either: earlier output intervals end no later than the last one.

That gives us a useful invariant: **after each input interval is processed, `merged` contains sorted, pairwise non-overlapping ranges covering all processed intervals.** Only the last output interval can still be extended by the next input interval.

## The scan

For each interval `[start, end]`, inspect the end of the last merged interval.

- If the output is empty, append a copy of the current interval.
- If `lastEnd < start`, there is a genuine gap. Append a new interval.
- Otherwise, the ranges overlap or touch. Keep the earlier start and update the end to `max(lastEnd, end)`.

The `max` matters for nested ranges. If the current interval is fully contained in the previous one, its end must not shrink the output.

![Animated walkthrough of sorting and merging the sample intervals](assets/merge-intervals-walkthrough.gif)

*The GIF processes the sample in sorted order. The static frame sequence is available as `assets/merge-intervals-walkthrough.png` if an image host does not play animation.*

## Walk through the example

The sample is already sorted, so the scan begins immediately.

| Current interval | Previous output end | Decision | Output after processing |
| --- | ---: | --- | --- |
| `[1,3]` | none | Start the first range | `[[1,3]]` |
| `[2,6]` | `3` | `3 >= 2`, merge and extend to `6` | `[[1,6]]` |
| `[8,10]` | `6` | `6 < 8`, there is a gap | `[[1,6],[8,10]]` |
| `[15,18]` | `10` | `10 < 15`, start another range | `[[1,6],[8,10],[15,18]]` |

The important comparison is between the current start and the end of the last merged interval. Do not compare only with the end of the immediately previous input interval. A chain can extend farther than that interval:

```text
[1, 4], [2, 5], [5, 8], [7, 9]

[1, 4] + [2, 5]  -> [1, 5]
[1, 5] + [5, 8]  -> [1, 8]
[1, 8] + [7, 9]  -> [1, 9]
```

At the third step, the active end is already `5`, not the original end `4`. At the fourth step it is `8`. The output itself is the state of the merge.

## Kotlin solution

File: `kotlin/0056-merge-intervals.kt`

```kotlin
class Solution {
    fun merge(intervals: Array<IntArray>): Array<IntArray> {
        intervals.sortBy { it[0] }
        val merged = mutableListOf<IntArray>()
        for (interval in intervals) {
            if (merged.isEmpty() || merged.last()[1] < interval[0]) {
                merged.add(interval.copyOf())
            } else {
                merged.last()[1] = maxOf(merged.last()[1], interval[1])
            }
        }
        return merged.toTypedArray()
    }
}
```

`sortBy { it[0] }` orders the input array by start. The scan then uses `merged.last()` as the only candidate that can overlap the current interval. `copyOf()` is intentional: the result owns its interval arrays rather than sharing the original inner arrays. The sort still changes the order of the outer `intervals` array, but updates to merged end values do not mutate the original interval pairs.

`maxOf` prevents a contained interval from reducing the current end. `toTypedArray()` converts the mutable result list to the required `Array<IntArray>` return type.

## Python solution

File: `python/0056-merge-intervals.py`

```python
from typing import List

class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        intervals.sort(key=lambda x: x[0])
        merged = []
        for start, end in intervals:
            if not merged or merged[-1][1] < start:
                merged.append([start, end])
            else:
                merged[-1][1] = max(merged[-1][1], end)
        return merged
```

Python sorts the outer list in place by each interval's first element. Destructuring makes the current endpoints explicit. A new two-element list is appended when a gap appears; otherwise only the end of the last output pair changes. Since each appended pair is newly created, the output does not alias the original inner lists.

Both implementations deliberately use the same strict comparison and the same `max` update. That makes the shared boundary behavior easy to review across languages.

## Correctness

We can prove the scan correct using the invariant stated earlier.

**Initialization.** Before processing any interval, `merged` is empty. It is sorted and pairwise non-overlapping, and it covers the empty set of processed intervals.

**Maintenance.** Assume the invariant holds before the next interval `[start, end]`. Because input is sorted by start, every existing merged interval begins no later than `start`. Also, existing merged intervals are pairwise separated and ordered. Therefore, only the last merged interval can overlap the new interval.

If the output is empty or `lastEnd < start`, the new interval is disjoint from every existing output interval and appending it preserves sorted order and non-overlap. Otherwise, the new interval overlaps or touches the last output interval. Replacing its end with `max(lastEnd, end)` gives the union of those two ranges, preserves its start, and cannot create an overlap with an earlier output interval. In either case, the result covers exactly the intervals processed so far.

**Termination.** The loop processes each of the `n` input intervals exactly once. When it finishes, the invariant says that `merged` is sorted, pairwise non-overlapping, and covers every input interval. That is precisely the required result.

## Complexity

Let `n` be the number of intervals.

| Operation | Time | Extra space |
| --- | --- | --- |
| Sort by start | `O(n log n)` | Implementation-dependent sorting workspace |
| Scan and merge | `O(n)` | `O(k)` output, where `k` is the number of merged ranges |
| Return conversion | `O(k)` in Kotlin for the result array | `O(k)` for the returned array container |

Overall time is **`O(n log n)`**, dominated by sorting. The scan is linear because each interval is visited once and each comparison/update is constant time. The result can contain as many as `n` intervals, so output storage is `O(n)`.

The Kotlin implementation additionally copies each interval that begins a new merged range, for a total of `O(k)` copied endpoint values. Its `toTypedArray()` allocates the returned array container. The Python implementation allocates a new two-element list for each output range. The sorting implementation may use temporary workspace; do not describe the entire algorithm as constant-space. Auxiliary workspace excluding the required output depends on the language runtime's sort implementation.

## Edge cases and common mistakes

| Case | Input | Expected output | What it checks |
| --- | --- | --- | --- |
| One interval | `[[2,5]]` | `[[2,5]]` | No comparison is needed |
| Touching endpoints | `[[1,4],[4,5]]` | `[[1,5]]` | Equality must merge |
| Nested interval | `[[1,10],[2,3]]` | `[[1,10]]` | The end must use `max` |
| Reverse input order | `[[8,10],[1,3]]` | `[[1,3],[8,10]]` | Sorting is required |
| Chain overlap | `[[1,4],[2,5],[5,8],[7,9]]` | `[[1,9]]` | Compare against the accumulated end |
| Separate ranges | `[[1,2],[4,5]]` | `[[1,2],[4,5]]` | A strict gap starts a new range |

Common mistakes:

- Using `lastEnd <= start` to detect separation. That incorrectly leaves `[1,4]` and `[4,5]` separate.
- Assigning `lastEnd = currentEnd` without `max`. A nested interval can shrink the accumulated range.
- Comparing against the previous input interval rather than the last merged interval. Earlier overlaps may have extended the active range.
- Forgetting that both supplied implementations sort their outer input collection in place. If a caller must preserve input order, sort a copy of the outer collection first.

## When this pattern is useful

The same sort-and-scan structure appears whenever ranges must be normalized before later work: consolidating calendar availability, combining covered address ranges, or coalescing adjacent time windows. The details of endpoint semantics matter. Some domains treat touching ranges as continuous, while others require a strict gap. Choose the comparison from the domain definition rather than copying it blindly.

A useful follow-up is **Insert Interval**. There, the existing intervals are already sorted and non-overlapping, so a new interval can be inserted and merged without sorting the entire collection. The invariant is similar, but the input guarantee changes the work required.

## References

- [LeetCode 56: Merge Intervals](https://leetcode.com/problems/merge-intervals/)
- [Kotlin implementation in this repository](https://github.com/synchz/leetcode/blob/main/kotlin/0056-merge-intervals.kt)
- [Python implementation in this repository](https://github.com/synchz/leetcode/blob/main/python/0056-merge-intervals.py)

The Kotlin and Python listings above are the exact implementations supplied for this article. Repository links are included as intended source paths; verify that both files are present on the target branch before publication.
