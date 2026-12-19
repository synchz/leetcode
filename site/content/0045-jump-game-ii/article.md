---
title: Counting jumps by BFS levels in one pass | LeetCode 45
cover: lc45-cover.png
source: PAGES-LC-0045-article.md
---

A breadth-first search (BFS) normally needs a queue to find the shortest path in an unweighted graph. In Jump Game II, the reachable positions form contiguous ranges. We can represent each BFS level using its right boundary, saving the queue and avoiding the work of enumerating every possible jump.

The important decision is when to increment the jump count. Incrementing it at every index, or jumping to the farthest possible landing position, can give the wrong answer.

## What we need to return

[LeetCode 45, Jump Game II](https://leetcode.com/problems/jump-game-ii/) is a Medium problem. Start at index 0 of a nonempty array called `nums`. At index `i`, the value `nums[i]` tells us how many positions we can move forward at most. A move may be shorter than that maximum, as long as it stays within the array. A zero does not allow any forward movement from that index.

Find the fewest jumps needed to arrive at the final index. We only need the count, not the sequence of landing positions.

For example, consider one of the official inputs:

```text
Input:  nums = [2, 3, 0, 1, 4]
Output: 2
```

Jump from index 0 to index 1, then from 1 to 4. Going directly to index 2 would leave us at a zero.

The constraints matter:

- `1 <= n <= 10,000`, where `n = nums.size` or `len(nums)`.
- `0 <= nums[i] <= 1,000`.
- The final index is guaranteed to be reachable.

This last guarantee means the solution does not need to return a special value for an impossible input.

## Why a straightforward search does extra work

Think of every array index as a vertex. Add a directed edge from index `i` to every valid forward landing position `j` satisfying `i < j <= min(n - 1, i + nums[i])`.

Every edge costs one jump. A BFS from index 0 would find the shortest path to the final index. It could use a queue and a visited array, treating every new group of discovered indices as one more jump.

A dynamic programming solution is another option. Let `dp[j]` contain the minimum jumps to reach index `j`. Initialize `dp[0] = 0` and all other entries to infinity. For each reachable index `i`, try all valid forward destinations and update:

```text
dp[j] = min(dp[j], dp[i] + 1)
```

Both approaches can examine many of the same potential landing positions. For the official example above, index 2 is reachable from both indices 0 and 1. There is no need to process both incoming edges if we can capture the rightmost position reachable at the next level instead.

If `M` is the maximum allowed jump length, each index has at most `min(M, n - 1)` outgoing edges. Enumerating them costs up to O(n min(n, M)) time and O(n) auxiliary space with implicit edges. More generally, this is O(n²) time when jump lengths can scale with the array length. Under the given constraints, `M <= 1,000`.

The question is whether the queue actually carries information we need.

## Replace the BFS queue with two boundaries

In this problem, if index `i` can reach index `r` in one jump, it can also reach every intervening position between them. Starting at index 0, this makes the set of positions reachable in at most a given number of jumps a prefix of the array.

Keep three integer variables:

| Variable | What it represents |
|---|---|
| `jumps` | Number of BFS levels entered, which is our jump count. |
| `currentEnd` | Farthest boundary reachable using at most `jumps` jumps. |
| `farthest` | Greatest candidate reach, `i + nums[i]`, seen so far while scanning positions. |

In Python the boundary is named `current_end`. The logic is the same.

All three start at zero. The current level initially contains only index 0.

At each index `i`, first calculate how far we can get from that position and merge it into the best reach:

```text
farthest = max(farthest, i + nums[i])
```

If `i == currentEnd`, we have finished scanning the current level. We now know the greatest reach that one more jump can provide. Increment `jumps` and assign `currentEnd = farthest`.

A boundary represents a set of possible landing positions, not a commitment to landing at its rightmost index. This distinction matters because a position inside the range may provide a much better next jump.

The implementations below scan indices 0 through `n - 2`. Once we can reach `n - 1`, no departure from that index is required. The scan may continue through earlier indices in the final reachable range, but cannot increment the count again because its boundary is already at or beyond the last index.

## Walk through three levels

Use this additional example to see why always landing as far as possible fails:

```text
nums = [3, 2, 1, 4, 0, 1, 2, 0, 0]
n = 9
target = 8
```

A greedy rule that chooses the largest immediate landing index takes index 0 to 3 and then 3 to 7. Index 7 contains zero, so that route gets stuck.

The boundary-based solution examines all positions in the current level before expanding to the next. The diagram follows the repository implementation, including every index it scans.

![Animated flowchart scanning the array, updating farthest, checking currentEnd, and returning three jumps.](assets/lc45-operation-flow.gif)

*The active flowchart step follows the loop as each boundary is reached. The final target is index 8.*

| i | nums[i] | i + nums[i] | farthest after update | currentEnd before | Boundary hit? | jumps after | currentEnd after |
|---:|---:|---:|---:|---:|:---:|---:|---:|
| 0 | 3 | 3 | 3 | 0 | Yes | 1 | 3 |
| 1 | 2 | 3 | 3 | 3 | No | 1 | 3 |
| 2 | 1 | 3 | 3 | 3 | No | 1 | 3 |
| 3 | 4 | 7 | 7 | 3 | Yes | 2 | 7 |
| 4 | 0 | 4 | 7 | 7 | No | 2 | 7 |
| 5 | 1 | 6 | 7 | 7 | No | 2 | 7 |
| 6 | 2 | 8 | 8 | 7 | No | 2 | 7 |
| 7 | 0 | 7 | 8 | 7 | Yes | 3 | 8 |

At index 0, `farthest` becomes 3. Since we are at the initial boundary, we enter level 1. Indices 1 through 3 are the new positions reachable with one jump.

The next expansion happens at index 3. Its candidate reaches 7, which completes level 1 and opens positions 4 through 7 using a second jump.

At index 6, the best next reach becomes 8. Before looking at index 7, predict what happens to `jumps`. It remains 2 because the current boundary is still 7.

Index 7 has no outgoing jump. Even so, when the scan reaches it, we already know that index 6 can take us to 8. The boundary moves to 8 and the count becomes 3. The loop then finishes without scanning index 8.

One valid minimum path is 0 to 3 to 6 to 8. It is reconstructed here for explanation; the algorithm computes only the minimum count.

## Kotlin solution

```kotlin
class Solution {
    fun jump(nums: IntArray): Int {
        var jumps = 0
        var currentEnd = 0
        var farthest = 0
        for (i in 0 until nums.size - 1) {
            farthest = maxOf(farthest, i + nums[i])
            if (i == currentEnd) {
                jumps++
                currentEnd = farthest
            }
        }
        return jumps
    }
}
```

`until` excludes its upper bound, so `0 until nums.size - 1` visits only indices through `nums.size - 2`. When the array has one element, this range is empty. The result remains zero.

The `Int` addition is safe here: the largest scanned index is at most 9,998 and the largest value is 1,000, so `i + nums[i]` is at most 10,998.

## Python solution

```python
from typing import List

class Solution:
    def jump(self, nums: List[int]) -> int:
        jumps = 0
        current_end = 0
        farthest = 0
        for i in range(len(nums) - 1):
            farthest = max(farthest, i + nums[i])
            if i == current_end:
                jumps += 1
                current_end = farthest
        return jumps
```

The Python loop uses `range(len(nums) - 1)`, which also excludes the last index and does not allocate a list of indices. The explicit `typing.List` import makes this example ready for a standalone Python file.

Both versions use the same update order. Calculate `farthest` before checking the boundary. Otherwise, we can finish a level without including its final index's reach.

## Why the greedy solution is optimal

Define `R(k)` as the greatest in-bounds index reachable from 0 using at most `k` jumps. We know that `R(0) = 0`.

Suppose all positions from 0 through `R(k)` are reachable in at most `k` jumps. From any one of those indices `i`, the next jump can extend the prefix to at most `min(n - 1, i + nums[i])`. Because jumps may land anywhere within the allowed interval, every intermediate position before the greatest such endpoint is reachable too.

Therefore:

```text
R(k + 1) = min(n - 1, max(i + nums[i] for 0 <= i <= R(k)))
```

This gives us an invariant: before reaching the target, `currentEnd` is the last index reachable with at most `jumps` jumps, and `farthest` is the maximum candidate endpoint from all scanned positions. Boundaries may temporarily be larger than `n - 1`; in that case their in-bounds interpretation is clipped to the final index.

At a boundary, the scan has considered every position in the current reachable prefix. Previously scanned positions do not need to be revisited because their maximum is already included in `farthest`. Incrementing the count and extending the boundary computes exactly the next BFS level.

If the target first enters the reachable prefix at level `k + 1`, no path with at most `k` jumps can reach it. At least one path with `k + 1` jumps exists. Hence the reported count is minimal.

Reachability guarantees that a boundary below `n - 1` can eventually advance. Once a boundary reaches or passes it, there is no further boundary hit in the scan. The finite loop ends after at most `n - 1` iterations.

## Time and space complexity

Let `n` be the number of array elements and `M` the maximum jump length.

| Approach | Worst-case time | Auxiliary space |
|---|---|---|
| BFS with implicit edges and a visited array | O(n min(n, M)), O(n²) if M grows with n | O(n) |
| Dynamic programming with forward transitions | O(n min(n, M)), O(n²) if M grows with n | O(n) |
| Greedy level boundaries | O(n) | O(1) |

For the greedy implementation, each of the `n - 1` indices is visited exactly once when `n > 1`. Its candidate calculation, maximum comparison and possible boundary update take constant time each. There is no sorting, hashing, queue, recursive call or copy of the input.

The result is a single integer, so output storage is also O(1). The input array is not modified. Returning early once the target lies inside the new boundary is a valid optimization, but it is not necessary and is not part of the linked repository solutions.

## Edge cases that expose mistakes

| Input | Expected jumps | Reason |
|---|---:|---|
| `[0]` | 0 | We start at the destination. |
| `[1, 0]` | 1 | A single jump finishes. |
| `[5, 0, 0, 0]` | 1 | Reach beyond the last index still permits a jump directly to it. |
| `[1, 1, 1, 1]` | 3 | Each forward move advances by exactly one. |
| `[2, 3, 1, 1, 4]` | 2 | The first official example. |
| `[2, 3, 0, 1, 4]` | 2 | The zero at index 2 is avoidable. |
| `[3, 2, 1, 4, 0, 1, 2, 0, 0]` | 3 | The last position inside a level is not always the best landing choice. |

Including the destination in the loop introduces an off-by-one error. For `[1, 0]`, the first iteration already sets the boundary to index 1 and counts one jump. Scanning index 1 would hit the boundary again and count a second jump unnecessarily. Stop the loop before the last index.

Also avoid replacing the maximum assignment with `farthest = i + nums[i]`. In the dry run, index 7 has a candidate of 7. Overwriting would lose the reach of 8 discovered at index 6.

## When this pattern applies

Deriving the boundary algorithm from BFS is more useful than memorizing the equality check. It explains why the algorithm can use constant space and why every jump needs to be counted only after processing an entire reachable level.

This compression depends on uniform jump costs, forward movement and the ability to land at any index within the jump interval. If only selected destinations are allowed or the jump cost varies, the prefix property or the level-based shortest-path argument may fail. A graph search or a different dynamic program may be necessary.

If an interviewer asks for the actual minimum path, three scalar variables are insufficient for reconstructing it directly. One option is to record which reachable index discovers each new position, processing each newly covered position only once. That adds O(n) parent storage and produces a shortest path in O(n) time, including reconstruction.

## Problem and source code

- [Official problem: Jump Game II](https://leetcode.com/problems/jump-game-ii/)
- [Kotlin implementation](https://github.com/synchz/leetcode/blob/main/kotlin/0045-jump-game-ii.kt)
- [Python implementation](https://github.com/synchz/leetcode/blob/main/python/0045-jump-game-ii.py)
- [Related problem: Jump Game (reachability rather than minimum jumps)](https://leetcode.com/problems/jump-game/)

The solution code is from the synchz/leetcode repository, copyright (c) 2026 synchz, under the [MIT License](https://github.com/synchz/leetcode/blob/main/LICENSE).
