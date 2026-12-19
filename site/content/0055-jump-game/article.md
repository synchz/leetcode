---
title: "LeetCode 55: Jump Game and the Farthest Reach"
cover: lc55-cover.png
source: PAGES-LC-0055-article.md
---

In Jump Game, choosing a specific jump is unnecessary. For `[2, 3, 1, 1, 4]`, the first value allows a jump from index 0 to index 2. But landing at index 1 gives us enough reach to finish immediately.

Instead of committing to a landing position, track the farthest index that any reachable position can get us to. That is enough to solve the problem in one pass.

## The problem

Start at index 0 of a nonempty array `nums`. At index `i`, you can move forward by any positive number of positions up to `nums[i]`. A zero allows no forward move from that index.

Determine whether the last index is reachable. Return a Boolean rather than a path or a jump count.

| Input | Expected output |
|---|---|
| `[2, 3, 1, 1, 4]` | `true` |
| `[3, 2, 1, 0, 4]` | `false` |

LeetCode classifies this as Medium. The constraints are `1 <= nums.length <= 10^4` and `0 <= nums[i] <= 10^5`. The important detail is that each value is a maximum, not a mandatory jump distance.

## From dynamic programming to one variable

A straightforward approach uses a Boolean array called `reachable`. Initially, mark index 0 as reachable. For every reachable index `i`, mark the indices from `i + 1` to `min(n - 1, i + nums[i])` as reachable. Return `reachable[n - 1]`.

This works, but it can mark the same positions many times. If several consecutive values are large, each reachable index may cover most of the remaining array.

Notice that no jump introduces a gap in the reachable positions. If index 0 is reachable and a reachable index extends our range, we can land at every intermediate position too. The set of positions we have discovered is always a continuous prefix of the array.

We can replace the Boolean array with a single integer, `farthest`, initialized to 0. It represents the greatest index our processed reachable positions can reach. The value may exceed the last index, which is harmless.

When scanning an index `i`:

1. If `i > farthest`, return false. We cannot reach the position, so its jump length cannot help.
2. Otherwise, update `farthest = max(farthest, i + nums[i])`.

If the scan finishes, return true.

## Follow the reach as the scan advances

![Animated flowchart showing the greedy scan, the reachable prefix and the return values for both example arrays.](assets/lc55-operation-flow.gif)

*The active step changes as the scan checks each index before extending its reachable prefix. Both the successful and blocked cases use the same algorithm.*

### Example 1: a reachable last index

Input: `[2, 3, 1, 1, 4]`. The last index is 4 and `farthest` starts at 0.

| i | nums[i] | farthest before | Candidate i + nums[i] | farthest after |
|---:|---:|---:|---:|---:|
| 0 | 2 | 0 | 2 | 2 |
| 1 | 3 | 2 | 4 | 4 |
| 2 | 1 | 4 | 3 | 4 |
| 3 | 1 | 4 | 4 | 4 |
| 4 | 4 | 4 | 8 | 8 |

At index 0, we establish that indices 1 and 2 are reachable. Index 1 extends that prefix through index 4.

Before reading the next row, consider index 2. Its own reach is only 3. Should `farthest` drop from 4 to 3? No. The earlier position already established that index 4 is reachable. Taking the maximum preserves that information.

The repository implementation scans the remaining indices and returns true after the loop. It does not stop as soon as `farthest` reaches the target. A valid path is to land at index 1, then at index 4, but the algorithm never needs to construct it.

### Example 2: a zero blocks the reachable prefix

Input: `[3, 2, 1, 0, 4]`.

| i | nums[i] | farthest before | Candidate i + nums[i] | farthest after |
|---:|---:|---:|---:|---:|
| 0 | 3 | 0 | 3 | 3 |
| 1 | 2 | 3 | 3 | 3 |
| 2 | 1 | 3 | 3 | 3 |
| 3 | 0 | 3 | 3 | 3 |
| 4 | Not read | 3 | Not evaluated | Return false |

Indices 0 through 3 are reachable, but none can reach index 4. At index 4 the guard `i > farthest` is true. The algorithm returns false without using the value 4 at that position.

A zero alone does not imply failure. In `[2, 0, 1]`, index 0 can reach index 2 directly.

## Kotlin solution

```kotlin
class Solution {
    fun canJump(nums: IntArray): Boolean {
        var farthest = 0
        for (i in nums.indices) {
            if (i > farthest) {
                return false
            }
            farthest = maxOf(farthest, i + nums[i])
        }
        return true
    }
}
```

`nums.indices` iterates over valid array positions without creating a collection of indices. `maxOf` compares the existing boundary with the reach from the current index.

Under the official constraints, the largest possible candidate is 9,999 + 100,000 = 109,999. Kotlin's `Int` can represent it, so overflow is not a concern for this problem.

## Python solution

```python
from typing import List

class Solution:
    def canJump(self, nums: List[int]) -> bool:
        farthest = 0
        for i in range(len(nums)):
            if i > farthest:
                return False
            farthest = max(farthest, i + nums[i])
        return True
```

The Python version uses the same guard and update order. `range(len(nums))` does not materialize a list of indices. The explicit `List` import makes the example usable outside LeetCode's provided environment.

Both implementations are from the [synchz/leetcode repository](https://github.com/synchz/leetcode), with the Python import added for standalone execution.

## Why the greedy boundary is sufficient

Use the following invariant at the beginning of each iteration `i`, provided the algorithm has not returned false:

- Every valid index from 0 through `min(farthest, n - 1)` is reachable.
- `farthest` is the maximum of 0 and the candidate reaches from all previously processed positions.

Initially, index 0 is reachable and no positions have been processed, so `farthest = 0` satisfies both statements.

If `i <= farthest`, the first statement guarantees index `i` is reachable. From there, every position through `i + nums[i]` within the array is reachable. This range touches or overlaps the existing prefix. Taking the maximum preserves both statements for the next iteration.

If `i > farthest`, reaching index `i` or any position beyond it would require a forward jump from an earlier reachable position that crosses the boundary. All earlier positions have already been processed, and their maximum possible reach is `farthest`. Such a crossing is impossible. Returning false is therefore correct.

If the loop finishes, every index passed the reachability guard, including the last one. The function can safely return true. The loop terminates because the index advances once per iteration over a finite array.

The invariant relies on nonnegative maximum jump lengths and the freedom to choose any shorter positive jump. If only exact jump lengths were allowed, reachable positions would not necessarily form a prefix.

## Time and space complexity

Let `n` be the number of elements in `nums`.

| Approach | Worst-case time | Auxiliary space |
|---|---|---|
| Forward dynamic programming | O(n²) | O(n) |
| Greedy reach scan | O(n) | O(1) |

Dynamic programming examines at most n positions. A reachable position can mark up to n - 1 further positions, leading to a quadratic worst case even when overlapping marks are already true. The Boolean array occupies linear space.

The greedy version performs a comparison, addition and maximum operation per reachable index. It can return false early, but it visits all n elements on successful inputs. The worst-case bound is therefore O(n), not an average or amortized guarantee.

Only the loop index and `farthest` are needed, so auxiliary space is O(1). Neither solution modifies the input. Both return a Boolean using O(1) output space. There is no recursive stack, sorting, hashing or copy of the input.

## Boundary cases and a common mistake

| Input | Expected | Reason |
|---|---|---|
| `[0]` | true | Already at the last index. |
| `[0, 1]` | false | No way to leave index 0. |
| `[2, 0, 0]` | true | The initial jump can land at the last index. |
| `[1, 0, 2]` | false | The reachable prefix ends at index 1. |
| `[1, 1, 1, 1]` | true | The boundary advances one index at a time. |
| `[100000, 0]` | true | The maximum jump permits a shorter valid jump. |

The most damaging mistake is updating `farthest` before checking whether `i` is reachable. In `[0, 2, 0]`, an incorrect implementation could use the 2 at unreachable index 1 to invent a path to index 2. Check the guard first.

If only reachability is required, the single boundary is preferable to the dynamic programming table because it preserves exactly the state needed for the answer. An optional improvement is to return true immediately after the update when `farthest >= nums.lastIndex` in Kotlin, or `farthest >= len(nums) - 1` in Python. That saves work on some inputs without changing the worst-case bounds. The linked implementations use the full scan shown above.

For an interview follow-up, [Jump Game II](https://leetcode.com/problems/jump-game-ii/) asks for the minimum number of jumps on inputs guaranteed to be reachable. Knowing only the farthest discovered index does not tell us how many jumps were used. We need to distinguish the boundary of the current jump count from the next reachable boundary.

## References and implementations

- [Original problem: LeetCode 55, Jump Game](https://leetcode.com/problems/jump-game/)
- [Kotlin implementation](https://github.com/synchz/leetcode/blob/main/kotlin/0055-jump-game.kt)
- [Python implementation](https://github.com/synchz/leetcode/blob/main/python/0055-jump-game.py)

Code copyright (c) 2026 synchz, available under the [MIT License](https://github.com/synchz/leetcode/blob/main/LICENSE).
