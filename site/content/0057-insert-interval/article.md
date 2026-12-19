---
title: "LeetCode 57: Insert Interval"
cover: lc57-cover.png
source: article.md
---

**Medium · Top Interview 150 · Array · Interval processing**

![LeetCode 57 cover: intervals [3,5], [6,7], and [8,10] merge with [4,8] into [3,10].](./assets/lc57-cover.png)

The input is already sorted, and its intervals do not overlap. That changes the problem substantially. We do not need to sort the intervals again or run a general merge over every element. We can preserve the existing order and scan once.

The implementation below separates the work into three phases: copy intervals before the new range, merge every interval that intersects the expanding range, and append the intervals after it.

## Problem statement

You are given `intervals`, a list of non-overlapping `[start, end]` pairs sorted by their start values, and another interval called `newInterval`. Insert the new interval while keeping the result sorted and non-overlapping. If it intersects existing intervals, combine them into one interval.

For example:

```text
Input:
intervals = [[1,2],[3,5],[6,7],[8,10],[12,16]]
newInterval = [4,8]

Output:
[[1,2],[3,10],[12,16]]
```

The constraint that matters most is the input ordering. There can be up to `10^4` intervals, but they are already sorted and non-overlapping. The empty input is valid. Intervals are closed ranges, so sharing an endpoint means sharing a point and therefore overlapping.

Official statement: [LeetCode 57, Insert Interval](https://leetcode.com/problems/insert-interval/description/).

## Why a general merge pass is unnecessary

A straightforward solution is to append `newInterval` to the input, sort all intervals by start, and run the standard merge algorithm. That approach works, but it performs work the input has already made unnecessary.

Sorting `n + 1` intervals costs `O(n log n)`. The input is already sorted, and only one interval is new. The location of that interval and the intervals it can affect can be discovered in a single left-to-right scan.

The existing intervals also have a useful property: because they do not overlap, once an interval lies completely before the new range, no later interval can overlap the new range from the left. The same ordering lets us stop merging as soon as the next interval begins after the current merged end.

## The three phases

Let `start` and `end` hold the current bounds of the new interval. They are mutable because each overlap can expand either boundary. Let `i` be the index of the next unprocessed interval, and let `result` contain intervals that are already known to belong in the answer.

### 1. Copy intervals that finish before the new interval

```kotlin
while (i < intervals.size && intervals[i][1] < start) {
    result.add(intervals[i])
    i++
}
```

The condition uses `intervals[i][1] < start`. An interval ending at `start` shares that endpoint with the new interval, so it must not be copied unchanged.

Because the input is sorted and non-overlapping, every interval copied in this phase is final. No future merge can reach backward and change it.

### 2. Expand the new interval across every overlap

```kotlin
while (i < intervals.size && intervals[i][0] <= end) {
    start = minOf(start, intervals[i][0])
    end = maxOf(end, intervals[i][1])
    i++
}
```

The second condition is `intervals[i][0] <= end`. If the next interval starts at the current end, both closed intervals contain that point and must merge.

Each merge widens the candidate range. This update matters because a later interval might not overlap the original `newInterval`, but it can overlap the range after an earlier interval extends its end. The loop therefore compares against the latest `end`, not the original one.

The start is updated with the minimum of both starts. The end is updated with the maximum of both ends. Since the input is non-overlapping and sorted, there is no need to revisit an earlier interval.

### 3. Insert the merged interval and append the suffix

```kotlin
result.add(intArrayOf(start, end))
while (i < intervals.size) {
    result.add(intervals[i])
    i++
}
```

When the merge loop stops, either every existing interval has been consumed or the next interval starts strictly after `end`. That interval and every interval after it can be appended unchanged.

The new interval is added exactly once, including when it does not overlap any existing interval or when the input is empty.

## Walk through the example

Use the official second example:

```text
intervals = [[1,2],[3,5],[6,7],[8,10],[12,16]]
newInterval = [4,8]
```

Start with `start = 4`, `end = 8`, and `i = 0`.

| Step | Interval at `i` | Decision | Current range | Result |
|---|---|---|---|---|
| 1 | `[1,2]` | End 2 is less than start 4. Copy it. | `[4,8]` | `[[1,2]]` |
| 2 | `[3,5]` | Start 3 is at most end 8. Merge. | `[3,8]` | `[[1,2]]` |
| 3 | `[6,7]` | Start 6 is at most end 8. Merge. | `[3,8]` | `[[1,2]]` |
| 4 | `[8,10]` | Start 8 equals end 8. Merge at the shared endpoint. | `[3,10]` | `[[1,2]]` |
| 5 | `[12,16]` | Start 12 is greater than end 10. Stop merging. | `[3,10]` | `[[1,2]]` |

The algorithm inserts `[3,10]`, then appends `[12,16]`. The final result is `[[1,2],[3,10],[12,16]]`.

![Animated flowchart showing the copy, merge, and append phases for intervals [[1,2],[3,5],[6,7],[8,10],[12,16]] and newInterval [4,8].](./assets/lc57-operation-flow.gif)

*The active interval changes as the scan moves. The merge range grows from `[4,8]` to `[3,10]`; the interval beginning at 8 is included because the endpoint is shared.*

If the destination cannot play the animation, replace it with `lc57-flow-trace.png` from the same asset directory. Do not display both versions in the same slot by default.

## Kotlin solution

The following is the supplied implementation, kept unchanged.

```kotlin
class Solution {
    fun insert(intervals: Array<IntArray>, newInterval: IntArray): Array<IntArray> {
        val result = mutableListOf<IntArray>()
        var start = newInterval[0]
        var end = newInterval[1]
        var i = 0
        while (i < intervals.size && intervals[i][1] < start) {
            result.add(intervals[i])
            i++
        }
        while (i < intervals.size && intervals[i][0] <= end) {
            start = minOf(start, intervals[i][0])
            end = maxOf(end, intervals[i][1])
            i++
        }
        result.add(intArrayOf(start, end))
        while (i < intervals.size) {
            result.add(intervals[i])
            i++
        }
        return result.toTypedArray()
    }
}
```

`mutableListOf<IntArray>()` stores the answer while its size is not known in advance. The two bounds are copied from `newInterval` into local variables. The algorithm never writes to `newInterval` or to an existing interval's endpoints.

`minOf` and `maxOf` widen the range when an overlap is found. Finally, `toTypedArray()` creates the array required by the LeetCode interface. It copies the list's references into a new array; it does not deep-copy every `IntArray`.

Repository source: [kotlin/0057-insert-interval.kt](https://github.com/synchz/leetcode/blob/main/kotlin/0057-insert-interval.kt).

## Python solution

The Python implementation follows the same conditions and update order.

```python
from typing import List

class Solution:
    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:
        result = []
        start, end = newInterval
        i = 0
        while i < len(intervals) and intervals[i][1] < start:
            result.append(intervals[i])
            i += 1
        while i < len(intervals) and intervals[i][0] <= end:
            start = min(start, intervals[i][0])
            end = max(end, intervals[i][1])
            i += 1
        result.append([start, end])
        while i < len(intervals):
            result.append(intervals[i])
            i += 1
        return result
```

Tuple unpacking initializes the local bounds. Python's `min` and `max` have the same role as Kotlin's `minOf` and `maxOf`. The merged interval is a new list, and the final `result` is returned directly.

Repository source: [python/0057-insert-interval.py](https://github.com/synchz/leetcode/blob/main/python/0057-insert-interval.py).

## Correctness argument

The scan maintains three regions of the input: intervals already copied to `result`, intervals consumed into the current merged range, and intervals not yet visited.

**Copied prefix.** Every interval copied in phase one ends strictly before `start`. It cannot overlap `newInterval`. Since the input is sorted and its original intervals do not overlap, these copied intervals remain ordered and cannot overlap the inserted range.

**Merged range.** At the start of each iteration in phase two, `[start, end]` is the union of `newInterval` and every interval consumed by that phase. The loop consumes the next interval exactly when its start is at most the current end. The `min` and `max` updates replace the current range with the union of the two overlapping closed intervals. Thus the invariant remains true after every iteration.

**Remaining suffix.** When phase two stops, the next interval, if one exists, starts strictly after `end`. All later intervals start no earlier than it because the input is sorted. They cannot overlap the merged range, so appending them unchanged preserves order and non-overlap.

The result contains the copied prefix, the union of the new interval and all intervals that overlap it, and the untouched suffix. These regions cover every input interval exactly once, and the new interval is added exactly once. Therefore the returned intervals are sorted, non-overlapping, and represent the required insertion.

## Complexity analysis

Let `n` be the number of existing intervals.

- **Time: `O(n)`.** The first loop advances `i` over the prefix. The second loop advances it over the overlapping region. The final loop advances it over the suffix. The index only increases, so each existing interval is examined once and appended at most once. The final Kotlin `toTypedArray()` copies `n + 1` or fewer references and remains linear.
- **Output space: `O(n)`.** `result` stores up to `n + 1` interval references. The returned array/list is the required output.
- **Auxiliary space excluding output: `O(1)`.** The algorithm keeps only `start`, `end`, and `i` as scalar state. It does not allocate a sorting buffer or a second collection beyond the output itself.

The input size is bounded by `10^4`, but the linear scan is useful for a stronger reason than the constraint: it takes advantage of the ordering the caller already guarantees.

## Edge cases worth checking

| Case | Input intervals | New interval | Expected result |
|---|---|---|---|
| Empty input | `[]` | `[2,5]` | `[[2,5]]` |
| Insert before all | `[[3,4],[6,8]]` | `[0,1]` | `[[0,1],[3,4],[6,8]]` |
| Insert after all | `[[1,2],[4,5]]` | `[7,9]` | `[[1,2],[4,5],[7,9]]` |
| No overlap between intervals | `[[1,2],[6,8]]` | `[3,5]` | `[[1,2],[3,5],[6,8]]` |
| Fully contained | `[[1,10]]` | `[3,5]` | `[[1,10]]` |
| New interval contains several | `[[2,3],[5,6],[8,9]]` | `[1,10]` | `[[1,10]]` |
| Shared endpoint | `[[1,3],[6,9]]` | `[3,6]` | `[[1,9]]` |

The shared-endpoint case is the one most likely to expose a comparison error. Replacing `<=` with `<` in the merge loop would leave `[6,9]` separate from `[3,6]`, even though both contain point 6.

## Common mistakes

- **Using strict inequality in the merge condition.** Closed intervals that share one endpoint overlap. The merge condition must include equality.
- **Comparing later intervals with the original end.** An earlier merge can extend `end`, making another interval overlap. Always use the updated bound.
- **Sorting the input again.** It adds `O(n log n)` work and ignores the most useful precondition.
- **Appending the new interval before processing overlaps.** That can put it in the wrong place or leave multiple overlapping ranges. Add it only after the merge phase has finished.
- **Assuming the output is deeply copied.** Kotlin and Python append references for untouched intervals. The merged interval is newly allocated, but the unchanged intervals are shared with the input. This is safe for the given implementation because it does not mutate those intervals. Callers that need an independent deep copy must copy each interval explicitly.

## When this pattern is useful

This scan applies when a sequence is already ordered, the existing ranges are disjoint, and one new range must be inserted while preserving those properties. It is a useful contrast with LeetCode 56, Merge Intervals. In that problem, the input may require sorting before a merge pass. Here, the sorted and non-overlapping preconditions let us avoid that work and isolate the only range that can change.

A useful interview follow-up is what changes if the input intervals are not sorted or may already overlap. In that case, these three phases are no longer justified by the input invariants. Normalize the existing intervals first, typically by sorting and merging, then insert the new range or merge it as part of that pass.

## References

- [LeetCode 57: Insert Interval](https://leetcode.com/problems/insert-interval/description/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0057-insert-interval.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0057-insert-interval.py)
- [LeetCode 56: Merge Intervals](https://leetcode.com/problems/merge-intervals/description/)

---

*The Kotlin and Python implementations in this walkthrough use the supplied solution logic. The repository links point to the corresponding public source files.*
