---
title: "LeetCode 274. H-Index: Find the Last Rank That Qualifies"
cover: lc274-cover.png
source: PAGES-LC-0274-article.md
---

![H-Index cover showing sorted citation counts 6, 5, 3, 1 and 0 against ranks 1 through 5. Three ranks qualify.](assets/lc274-cover.png)

A paper with 1,000 citations cannot give a researcher an H-index of 1,000 unless there are also enough other papers to support that number. This is what makes LeetCode 274 different from finding a maximum or adding citations.

The useful decision is to compare each paper's citation count with its rank after sorting. Once a rank fails, every higher rank fails too.

## What the problem asks

Given an integer array `citations`, each entry records how many citations one research paper received. Return the greatest integer `h` for which there are at least `h` papers with `h` or more citations each.

For example:

```text
citations = [3, 0, 6, 1, 5]
Expected output = 3
```

Three papers have at least three citations (3, 6 and 5). Only two have at least four citations, so four is not a valid answer.

LeetCode classifies the problem as Medium. There are between 1 and 5,000 papers, and each citation count is between 0 and 1,000. The input is not guaranteed to be sorted.

Let `n = citations.length` (or `len(citations)` in Python). An important bound follows: `0 <= h <= n`. There cannot be more qualifying papers than there are papers in total.

## Start with the direct approach

Try every candidate `h` from `n` down to zero. For each candidate, scan the entire input and count the papers with at least `h` citations.

```text
for h from n down to 0:
    count = number of citations >= h
    if count >= h:
        return h
```

The first valid candidate is the answer, because candidates are tested largest first. This works, but the same papers are scanned repeatedly. For an array of zeros, the method may check every positive candidate before reaching zero.

With up to `n + 1` scans over `n` papers, the worst-case time is O(n²). The count and candidate require O(1) auxiliary space.

## Replace repeated counts with ranks

Sort the citations in descending order.

```text
Original: [3, 0, 6, 1, 5]
Sorted:   [6, 5, 3, 1, 0]
```

At zero-based index `i`, the candidate is `i + 1`, the number of papers in the prefix ending at that index. The current citation count is the smallest in that prefix.

If `sorted[i] >= i + 1`, every paper before that index also has at least `i + 1` citations. Record that rank as the best valid `h`.

If the comparison fails, the remaining values can only stay the same or decrease while the required rank increases. There is no reason to scan further.

The Kotlin solution keeps a new sorted list, and the Python solution sorts the input list directly. Neither needs a separate frequency map for this approach.

## Walk through the example

Both implementations start with `h = 0`. They compare the current citation count, labeled `c` in the flowchart, with its one-based rank.

![Animated flowchart of sorting and scanning citations 3, 0, 6, 1, 5. Ranks 1, 2 and 3 pass, rank 4 fails, and the algorithm returns 3.](assets/lc274-operation-flow.gif)

| Index `i` | Rank `i + 1` | Citation count | Comparison | `h` after check |
|---:|---:|---:|---|---:|
| 0 | 1 | 6 | 6 >= 1, pass | 1 |
| 1 | 2 | 5 | 5 >= 2, pass | 2 |
| 2 | 3 | 3 | 3 >= 3, pass | 3 |
| 3 | 4 | 1 | 1 >= 4, fail | 3 |
| 4 | 5 | 0 | Not visited | 3 |

Pause at index 2. If the current paper has exactly three citations, should we increase `h`?

Yes. Equality qualifies. The first three values are 6, 5 and 3, so all three papers satisfy the threshold of three. At index 3, the fourth paper has only one citation. The loop stops and returns the previously recorded value, 3.

## Kotlin solution

```kotlin
class Solution {
    fun hIndex(citations: IntArray): Int {
        val sorted = citations.sortedDescending()
        var h = 0
        for (i in sorted.indices) {
            if (sorted[i] >= i + 1) {
                h = i + 1
            } else {
                break
            }
        }
        return h
    }
}
```

`sortedDescending()` on an `IntArray` returns a sorted `List<Int>` without rearranging the caller's input. `sorted.indices` supplies zero-based positions. The value `i + 1` represents a count of papers, not an array index.

The assignment to `h` must occur only after the comparison succeeds. If every comparison passes, the loop naturally finishes with `h = n`.

## Python solution

```python
class Solution:
    def hIndex(self, citations):
        citations.sort(reverse=True)
        h = 0
        for i, c in enumerate(citations):
            if c >= i + 1:
                h = i + 1
            else:
                break
        return h
```

`citations.sort(reverse=True)` rearranges the caller's list in place. `enumerate(citations)` yields the zero-based index and its citation count. The same threshold and early break apply.

If the input order matters to a caller, use `sorted(citations, reverse=True)` instead and iterate over that new list. That is a proposed non-mutating variant, not a change to the repository solution.

## Why stopping early is correct

Let the sorted sequence be `s[0], s[1], ..., s[n - 1]`. A positive candidate `k` is feasible exactly when `s[k - 1] >= k`.

If this inequality holds, at least the first `k` papers meet the threshold. If it fails, at most `k - 1` papers can meet that threshold, since every later citation count is no larger.

The loop maintains the invariant that `h` is the greatest feasible rank checked so far. It updates `h` when the next comparison passes and leaves it unchanged when a comparison fails.

Suppose rank `k` fails. For any rank `j > k`, the descending ordering gives `s[j - 1] <= s[k - 1] < k < j`. Therefore rank `j` fails as well. No later rank can improve the answer.

The loop either encounters that first failure or runs out of papers. In both cases, `h` is the maximum feasible value. The initial value zero covers the case where no positive rank qualifies.

## Time and space complexity

| Approach | Worst-case time | Auxiliary space |
|---|---|---|
| Test every candidate | O(n²) | O(1) |
| Sort and scan (Kotlin) | O(n log n) | O(n) |
| Sort and scan (Python) | O(n log n) | O(n) |
| Count capped citation buckets | O(n) | O(n) |

Sorting dominates the scan, which makes at most `n` comparisons and uses only a constant amount of additional state. The time bounds in the table use the standard worst-case sorting cost on modern Kotlin/JVM and CPython.

Kotlin's sorted list requires O(n) extra storage, including the sorted result and any sorting workspace; the conversion can also box integer values. Python's `list.sort` mutates the input but can still require O(n) temporary storage in the worst case. In-place sorting does not automatically mean constant auxiliary space.

The returned answer is one integer in all approaches, so output storage is O(1).

## Can the answer be found without sorting?

The bound `h <= n` lets us use an array of `n + 1` counters.

For each citation count `c`, increment `buckets[min(c, n)]`. Bucket `n` includes every paper with at least `n` citations. We lose no information relevant to the answer by grouping them together: no candidate can exceed `n`.

Scan the buckets from `n` down to zero while accumulating their frequencies.

```text
buckets = n + 1 zero counters
for c in citations:
    buckets[min(c, n)] += 1

total = 0
for h from n down to 0:
    total += buckets[h]
    if total >= h:
        return h
```

When bucket `h` has been added, `total` equals the number of papers with at least `h` citations. Returning the first valid candidate therefore returns the largest feasible H-index.

For the same example, `n = 5` and the buckets are `[1, 1, 0, 1, 0, 2]`. The descending totals at candidates 5, 4 and 3 are 2, 2 and 3. Candidate 3 is the first to qualify.

The counting pass takes O(n), initializing the counters takes O(n), and the descending pass takes O(n). The total is O(n) time and O(n) auxiliary space. The input order is preserved.

For an interview, the rank-based solution is a good starting point because the proof is short and the implementation is easy to inspect. When linear time is required, the bucket approach makes better use of the bounded answer. If the input is already sorted in ascending order, as in H-Index II, the rank condition also supports binary search in O(log n) time.

## Edge cases worth checking

| Input | Expected H-index | Reason |
|---|---:|---|
| `[0]` | 0 | No positive threshold qualifies. |
| `[1]` | 1 | Equality must count. |
| `[1, 3, 1]` | 1 | Only one paper reaches two citations. |
| `[0, 0, 0]` | 0 | First rank fails. |
| `[2, 2, 2]` | 2 | Rank three fails. |
| `[1000, 1000, 1000]` | 3 | The answer is bounded by the paper count. |
| `[5, 4, 3, 2, 1]` | 3 | Stops at rank four. |

A common mistake is testing `c >= i` instead of `c >= i + 1`. On `[0]`, this would let the first paper qualify even though it has no citations. Another mistake is using strict greater-than, which rejects valid equality cases such as `[1]`.

## References and implementations

- [LeetCode 274. H-Index](https://leetcode.com/problems/h-index/)
- [Kotlin repository solution](https://github.com/synchz/leetcode/blob/main/kotlin/0274-h-index.kt)
- [Python repository solution](https://github.com/synchz/leetcode/blob/main/python/0274-h-index.py)
- [Kotlin sortedDescending API](https://kotlinlang.org/api/latest/jvm/stdlib/kotlin.collections/sorted-descending.html)
- [LeetCode 275. H-Index II](https://leetcode.com/problems/h-index-ii/)

The Kotlin and Python implementations are reproduced from the public repository `synchz/leetcode`, licensed under the [MIT License](https://github.com/synchz/leetcode/blob/main/LICENSE) (Copyright (c) 2026 synchz). The bucket alternative is provided as explanatory pseudocode.
