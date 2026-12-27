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
