---
title: "LeetCode 77: Generating Combinations with Pruned Backtracking"
cover: lc77-cover.png
source: article.md
---

When generating combinations, the next number depends on two things: the last number selected and how many positions still need to be filled. Both constraints can be enforced before making another recursive call.

For LeetCode 77, that gives us a relatively small implementation with no duplicate results and no recursive calls into prefixes that cannot be completed.

## The problem

Select exactly `k` distinct integers from 1 through `n` and return every possible selection. Order within a selection does not matter, so choosing 1 and 2 is the same as choosing 2 and 1. The output lists may appear in any order.

For example:

```text
n = 4, k = 2
[[1,2], [1,3], [1,4], [2,3], [2,4], [3,4]]
```

The [official LeetCode problem](https://leetcode.com/problems/combinations/) is rated Medium. It specifies `1 <= n <= 20` and `1 <= k <= n`. The function must return the actual selections, rather than just their count.

## Start with the simplest search

We could enumerate all subsets of the numbers from 1 to `n` using a binary mask and keep only the ones containing `k` elements. There are `2^n` masks because each number can be included or excluded independently.

Scanning all `n` positions for every mask takes O(n × 2^n) time. Even if a population count filters masks before we build their lists, we still enumerate all `2^n` possibilities. For `n = 20, k = 1`, there are only 20 answers, but the mask search considers 1,048,576 masks.

Instead, build a selection directly. Once we choose 2 as the first number, the remaining numbers must be greater than 2. We do not need a visited set, and we never generate [2,1] after [1,2].

This is backtracking: choose a candidate, explore the choices that follow it, then undo the choice before trying another candidate at the same level.

## Define the state before writing recursion

The implementation uses four pieces of state:

- `path`: a mutable list containing the numbers chosen so far.
- `result`: the final list of completed selections, each stored as an independent snapshot.
- `start`: the smallest candidate allowed in the current recursive call.
- `need`: how many more numbers the current path requires, calculated as `k - path.size` in Kotlin.

The root call is `backtrack(1)`, with an empty path. Whenever we select `num`, the next call starts at `num + 1`. The path therefore remains strictly increasing.

When the path has exactly `k` numbers, save a copy and return to the caller. We can reuse the same working list because the caller removes the last candidate after recursion finishes.

## Prune choices that cannot fill the remaining positions

Suppose we still need `need` numbers and the next candidate is `num`. Including that candidate, there are `n - num + 1` numbers available.

For the branch to be feasible:

```text
n - num + 1 >= need
num <= n - need + 1
```

That is the loop's inclusive upper bound. Kotlin uses `start..n - need + 1`. Python's range excludes its stop value, so the equivalent is `range(start, n - need + 2)`.

For `n = 4, k = 2`, the root requires two numbers. Its last possible first choice is 3. Starting with 4 would leave no second number to select.

I prefer applying this bound inside the candidate loop to generating incomplete branches and rejecting them later. The bound expresses the remaining capacity directly and reduces the number of recursive calls, particularly when `k` is close to `n`.

## Walk through n = 4, k = 2

At the root, `start = 1`, `path = []` and `need = 2`. The root loop considers candidates 1, 2 and 3.

After selecting 1, the next recursive call has `start = 2`, `path = [1]` and `need = 1`. Its loop can consider 2, 3 and 4.

| Action | Working path | Saved selections |
| --- | --- | --- |
| Choose 1 | [1] | 0 |
| Choose 2, save, then return | [1,2] | 1 |
| Remove 2 | [1] | 1 |
| Choose 3, save, then return | [1,3] | 2 |
| Remove 3 | [1] | 2 |
| Choose 4, save, then return | [1,4] | 3 |
| Remove 4, then remove 1 | [] | 3 |
| Choose 2 and explore 3, 4 | [] after restoration | 5 |
| Choose 3 and explore 4 | [] after restoration | 6 |

After removing 2 from [1,2], what should the next candidate be? It is 3, because the caller resumes its existing loop. We do not restart at 1 or allocate a new working list.

![Animated flowchart of the backtracking decisions, working path and six saved combinations](assets/lc77-backtracking-flow.gif)

*The flowchart follows every recursive call, save and undo operation for n = 4 and k = 2. The root loop ends at 3.*

The completed lists are [1,2], [1,3], [1,4], [2,3], [2,4] and [3,4]. At the end, the shared working path is empty again, but the result still contains all six lists.

## Kotlin implementation

```kotlin
// 77. Combinations
// https://leetcode.com/problems/combinations/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Build combinations with backtracking, choosing numbers in increasing order
//   from 1 to n. Add a number, recurse starting from the next one, then remove
//   it. Stop a branch early when the numbers left cannot fill the remaining
//   slots. When the path holds k numbers, record a copy.
//
// Complexity: O(k * C(n, k)) time, O(k) auxiliary space (excluding output)

class Solution {
    fun combine(n: Int, k: Int): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        val path = mutableListOf<Int>()

        fun backtrack(start: Int) {
            if (path.size == k) {
                result.add(path.toList())
                return
            }
            val need = k - path.size
            for (num in start..n - need + 1) {
                path.add(num)
                backtrack(num + 1)
                path.removeAt(path.size - 1)
            }
        }

        backtrack(1)
        return result
    }
}
```

[View the Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0077-combinations.kt).

The local function captures `path`, `result`, `n` and `k`. Each invocation has its own `start` and loop position, even though the lists are shared.

`path.toList()` stores a snapshot of the current selection. The later `removeAt(path.size - 1)` affects only the working path. Removing the final element of this array-backed mutable list does not require shifting the earlier elements.

The inclusive IntRange is empty if its lower endpoint exceeds its upper endpoint. In this pruned search, every reachable incomplete prefix has at least one completion.

## Python implementation

```python
# 77. Combinations
# https://leetcode.com/problems/combinations/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Build combinations with backtracking, choosing numbers in increasing order
#   from 1 to n. Add a number, recurse starting from the next one, then remove
#   it. Stop a branch early when the numbers left cannot fill the remaining
#   slots. When the path holds k numbers, record a copy.
#
# Complexity: O(k * C(n, k)) time, O(k) auxiliary space (excluding output)

class Solution:
    def combine(self, n: int, k: int) -> List[List[int]]:
        result = []
        path = []

        def backtrack(start: int) -> None:
            if len(path) == k:
                result.append(path[:])
                return
            need = k - len(path)
            for num in range(start, n - need + 2):
                path.append(num)
                backtrack(num + 1)
                path.pop()

        backtrack(1)
        return result
```

[View the Python solution](https://github.com/synchz/leetcode/blob/main/python/0077-combinations.py).

The file uses the LeetCode-provided `List` type. For standalone execution on Python versions that evaluate type annotations when defining the function, add `from typing import List`.

Python's `path[:]` copies the selected numbers. `path.pop()` removes the last one, restoring the working list. The exclusive range endpoint is one higher than the Kotlin endpoint, so both loops consider exactly the same candidates.

## Why the algorithm returns every selection exactly once

At the start of each call, the working path is a strictly increasing prefix of distinct numbers from 1 through `n`. If it is nonempty, `start` is one greater than its final number. The root satisfies the invariant with an empty path and `start = 1`.

Selecting a candidate from the loop preserves the invariant because that candidate is at least `start`. The child call passes `num + 1`, preventing reuse and reverse ordering. After the child returns, removing the final element restores the parent's prefix.

To see why no selection is missed, take any valid combination and arrange it in increasing order. At each step its next number is at least `start`. It must also be at most `n - need + 1`, because enough larger numbers exist in that combination to fill the remaining positions. Its branch therefore survives the pruning bound at every level.

Each valid combination has exactly one increasing order. Since every loop candidate is considered once, that order corresponds to exactly one path in the search tree. No other path can generate it.

Each recursive call increases the path length by one until it reaches `k`. The finite candidate loops and the base case guarantee termination.

## Time and space complexity

Let `n` be the size of the input range and `k` the size of each selection. The number of completed selections is the binomial coefficient C(n,k) = n! / (k! × (n-k)!).

The pruned search visits only prefixes that can still be completed. Every visited node lies on at least one root-to-leaf path, and each of the C(n,k) leaves has a path of length `k` from the root. This bounds the total visited nodes by 1 + k × C(n,k).

Each edge involves an append and a removal, which take amortized O(1) time for the working array-backed list. Each completed selection requires O(k) time to copy. The copying work alone is proportional to k × C(n,k), so the total time is Θ(k × C(n,k)).

The maximum number of chosen elements is `k`, and the recursion uses at most `k + 1` frames. The auxiliary space is O(k). Retaining the output takes Θ(k × C(n,k)) additional space for the lists and their elements.

| Approach | Time | Auxiliary space, excluding results |
| --- | --- | --- |
| Scan every binary mask | O(n × 2^n) | O(k) when retaining at most one eligible list |
| Pruned backtracking | Θ(k × C(n,k)) | O(k) |

For `n = 20, k = 10`, C(20,10) is 184,756. Returning all selections necessarily stores 1,847,560 element positions. The output itself is the dominant cost; pruning cannot eliminate valid results.

## Edge cases and a mistake worth checking

| Input | Expected result |
| --- | --- |
| n = 1, k = 1 | [[1]] |
| n = 4, k = 1 | [[1], [2], [3], [4]] |
| n = 4, k = 4 | [[1,2,3,4]] |
| n = 3, k = 2 | [[1,2], [1,3], [2,3]] |
| n = 20, k = 20 | One selection containing 1 through 20 |

The common state-management mistake is appending the mutable `path` directly to `result`. If every result points to the same object, later backtracking changes earlier selections too. When the function finishes, those references point to the empty working list. Copying at the base case is part of correctness, rather than an optional optimization.

An interview follow-up is to generate selections lazily instead of returning them all at once. If the consumer only needs a few selections, an iterator can avoid holding every result in memory. It still needs to protect each yielded selection from later mutation. If every selection must be materialized, the output cost remains unavoidable.
