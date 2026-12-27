---
title: "LeetCode 46: Permutations with Backtracking and State Restoration"
cover: lc46-cover.png
source: article.md
---

Six distinct numbers have 720 possible arrangements. Any solution that returns every arrangement has to produce all 720, so the useful design decision is how to generate each one without repeating a number or corrupting a branch that has already finished.

LeetCode 46 is a good exercise in managing mutable state across recursive calls. The implementation can reuse one working list throughout the search, provided that every choice is undone when the recursive call returns.

## The problem

Return every ordering of the integers in `nums`. Each ordering must use all the input values exactly once. The order of the returned list does not matter.

For `nums = [1, 2, 3]`, one valid result is:

```text
[
  [1, 2, 3], [1, 3, 2],
  [2, 1, 3], [2, 3, 1],
  [3, 1, 2], [3, 2, 1]
]
```

The problem is rated Medium. Its constraints are:

- The array contains 1 to 6 elements.
- Each integer is between -10 and 10, inclusive.
- Every input value is distinct.

The last constraint matters. Choosing a different index always chooses a different value, so we do not need a separate mechanism to deduplicate equal values.

[Official problem: LeetCode 46, Permutations](https://leetcode.com/problems/permutations/)

## Why not generate every possible sequence first?

A straightforward exhaustive approach fills each of the `n` positions with any of the `n` values. It then checks whether the completed sequence uses each value once.

For three values, that produces 27 candidates, including invalid sequences such as `[1, 1, 2]`. Only six candidates are valid. At six values, it produces 46,656 candidates for 720 valid arrangements.

The unnecessary work starts when a value is selected for a second time. There is no reason to finish that candidate. If we track which indices are already part of the current arrangement, we can prevent that branch from being created.

## Build one position at a time

Backtracking is a search technique that makes a choice, explores the possibilities that follow from it, and reverses the choice before trying an alternative.

The implementation uses three pieces of state:

- `result`: the completed permutations. Each entry is an independent copy.
- `path`: the partial permutation being built. Its length also tells us which position we are filling.
- `used`: a Boolean array indexed by the original input. A true entry means that index is already in `path`.

At each call to `backtrack()`, first check whether the path is complete. If it is, save a copy and return. Otherwise, loop over the input indices. Skip those already marked used. For an available index, mark it, append its value to the path, recurse, remove the last value, and clear the mark.

The removal and reset are necessary because the next iteration is a sibling branch. It should begin from the same state as the previous iteration did.

## Walk through the recursive search

Start with `nums = [1, 2, 3]`, an empty path and `used = [false, false, false]`. The following animation follows the actual loops, including checks that skip an occupied index.

![Illustrative backtracking flow for input 1, 2, 3. The active step, path, used flags and saved permutations change as the search runs.](assets/lc46-backtracking-flow.gif)

*The search chooses an unused index, saves a full path, and restores state before exploring each alternative.*

| Event | path | used |
| --- | --- | --- |
| Start | [] | F F F |
| Choose index 0 | [1] | T F F |
| Choose index 1 | [1, 2] | T T F |
| Choose index 2 | [1, 2, 3] | T T T |
| Save first result | [1, 2, 3] | T T T |
| Undo index 2 | [1, 2] | T T F |
| Undo index 1 | [1] | T F F |
| Choose index 2 | [1, 3] | T F T |
| Choose index 1 | [1, 3, 2] | T T T |
| Save second result | [1, 3, 2] | T T T |

F and T mean false and true. When the call with `path = [1, 2]` finishes its loop, it returns to the call with `path = [1]`. That caller undoes index 1 and continues with index 2.

At this point, predict what the next completed arrangement will be after the entire branch starting with 1 is exhausted. The original call resumes its loop at index 1, so the next permutation is `[2, 1, 3]`.

The remaining calls save `[2, 3, 1]`, `[3, 1, 2]`, and `[3, 2, 1]`. When the root call finishes, `path` is empty again and all three flags are false. The result retains all six arrangements.

## Kotlin implementation

```kotlin
// 46. Permutations
// https://leetcode.com/problems/permutations/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Build permutations with backtracking and a used array. At each step, pick
//   a number that is not used yet, mark it, recurse, then unmark it and remove
//   it from the path. When the path length equals the input length, record a
//   copy.
//
// Complexity: O(n * n!) time, O(n) auxiliary space (excluding output)

class Solution {
    fun permute(nums: IntArray): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        val path = mutableListOf<Int>()
        val used = BooleanArray(nums.size)

        fun backtrack() {
            if (path.size == nums.size) {
                result.add(path.toList())
                return
            }
            for (i in nums.indices) {
                if (used[i]) continue
                used[i] = true
                path.add(nums[i])
                backtrack()
                path.removeAt(path.size - 1)
                used[i] = false
            }
        }

        backtrack()
        return result
    }
}
```

The Boolean array is indexed by position, rather than by the integer value itself. That also works for negative values and avoids building a set on every recursive call.

`path.toList()` creates a snapshot of the elements at the leaf. Storing `path` directly would save a reference to the same mutable list each time. Later removals would change the entries already added to `result`.

The last path element is removed by index because the last appended value is the choice that belongs to the current loop iteration.

[Full Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0046-permutations.kt)

## Python implementation

```python
# 46. Permutations
# https://leetcode.com/problems/permutations/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Build permutations with backtracking and a used array. At each step, pick
#   a number that is not used yet, mark it, recurse, then unmark it and remove
#   it from the path. When the path length equals the input length, record a
#   copy.
#
# Complexity: O(n * n!) time, O(n) auxiliary space (excluding output)

class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        result = []
        path = []
        used = [False] * len(nums)

        def backtrack() -> None:
            if len(path) == len(nums):
                result.append(path[:])
                return
            for i in range(len(nums)):
                if used[i]:
                    continue
                used[i] = True
                path.append(nums[i])
                backtrack()
                path.pop()
                used[i] = False

        backtrack()
        return result
```

LeetCode provides the `List` type in its Python environment. For standalone Python execution, add `from typing import List` before this repository code.

The slice `path[:]` performs the same snapshot operation as Kotlin's `toList()`. The list's `pop()` removes the most recent choice. The Boolean flag must then be reset before the loop advances.

[Full Python solution](https://github.com/synchz/leetcode/blob/main/python/0046-permutations.py)

## Why the algorithm is correct

At the beginning of every recursive call, the following invariant holds: `path` contains exactly the values from the indices marked true in `used`, in the order in which they were selected. No index appears twice.

Initially, both the path and the set of marked indices are empty. When we choose an unused index and append its value, the invariant remains true. A recursive call receives one more chosen index. After that call returns, removing the appended value and clearing the corresponding flag restore the caller's original state.

When the path reaches length `n`, it contains `n` distinct input indices, so it contains every input value exactly once. Every saved path is therefore a valid permutation.

For completeness, consider any valid permutation. Its first index is considered at the root. At the corresponding child, its second index is still unused, so that choice is also considered. Continuing this argument through all `n` positions gives a leaf representing that permutation. The algorithm explores all such choices.

Two distinct leaves must differ at some chosen index. Because the input values are distinct, their resulting value sequences differ too. Each permutation is saved exactly once.

Recursion terminates because every recursive step increases `path.size` (or `len(path)`) by one, and a call at length `n` returns immediately. Every loop considers only `n` indices.

## Time and space complexity

Let `n = nums.length` (or `len(nums)`) and let `n!` denote the number of permutations of `n` distinct elements.

For the generate-and-validate approach, there are `n^n` length-`n` candidates. Checking each candidate for unique indices using a Boolean array takes O(n) time, giving O(n * n^n) total time for that implementation. Generating recursively with one working sequence and a temporary validation array requires O(n) auxiliary space, plus the output.

For the backtracking implementation:

At depth `d`, the number of calls is `n! / (n-d)!`. There are exactly `n!` leaf calls at depth `n`. Across all internal depths, the number of calls is O(n!), since the sum of the reciprocal factorials is bounded by a constant.

Each internal call loops over all `n` input indices in this implementation, including the marked ones. Looking up and updating an array flag is constant time, and operations at the end of a dynamic list take amortized constant time. The loop work is O(n * n!).

Each leaf also copies `n` values into a new list, for O(n * n!) additional work. The final time complexity is therefore **Theta(n * n!)**. It matches the lower bound for writing out every permutation explicitly.

Auxiliary space, excluding returned results, is **O(n)**: the path, flags and at most `n + 1` active recursive calls are all linear in input size. The output itself holds `n!` lists with `n` elements each, so it requires **Theta(n * n!)** storage. Including the output, total space is Theta(n * n!).

| Approach | Time | Auxiliary space | Output storage |
| --- | --- | --- | --- |
| Generate and validate | O(n * n^n) | O(n) | Theta(n * n!) |
| Backtracking with used flags | Theta(n * n!) | O(n) | Theta(n * n!) |

## Edge cases worth checking

| Input | Expected behavior |
| --- | --- |
| [1] | [[1]] |
| [0, 1] | [[0, 1], [1, 0]] |
| [-10, 0, 10] | Six unique permutations, each containing all three values |
| [3, 1, 2] | Six unique permutations; the input does not need to be sorted |
| [1, 2, 3, 4, 5, 6] | 720 unique permutations of length six |

An empty array is outside the problem's constraints. With duplicates, the distinct-input assumption no longer holds: two different index sequences may produce identical value sequences.

## The failure mode to remember

Forgetting to reset `used[i]` after recursion prevents later branches from selecting that index. Forgetting to remove the last path element leaves a choice from the previous branch in the next branch. Both errors break state restoration, even though the recursion may still return.

A useful way to reason about this function is to treat each recursive iteration as a small transaction on the working state. When it returns normally, the caller's path and flags should look exactly as they did before the choice. The only intentional permanent change is the addition of completed results.

## Trade-offs and an interview follow-up

An alternative is in-place swap backtracking. Fix position `d` by swapping each index from `d` onward into that position, recurse, and swap back afterward. That removes the need for a separate used array, but modifies the input during the search and still needs O(n) recursion space and O(n) copying per result. Both approaches have the same asymptotic time and auxiliary space bounds.

For teaching and code review, the used-array version makes the constraint explicit and leaves the input untouched. If the task changes to streaming one permutation at a time rather than returning a list, the same search can emit snapshots individually and avoid retaining all results at once.

For duplicate values, consider [LeetCode 47, Permutations II](https://leetcode.com/problems/permutations-ii/). The state restoration idea remains, but the algorithm must additionally avoid equivalent choices at the same recursion depth.
