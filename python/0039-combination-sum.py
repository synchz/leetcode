# 39. Combination Sum
# https://leetcode.com/problems/combination-sum/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Sort the candidates, then backtrack from a start index. Each step may pick
#   the candidate at the current index again, so recurse with the same index.
#   Since the array is sorted, break as soon as a candidate exceeds the
#   remaining target. When the remaining target hits 0, record a copy.
#
# Complexity: O(N^(T/M + 1)) time, O(T/M) auxiliary space (excluding output)

class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        result = []
        path = []
        candidates.sort()

        def backtrack(start: int, remaining: int) -> None:
            if remaining == 0:
                result.append(path[:])
                return
            for i in range(start, len(candidates)):
                c = candidates[i]
                if c > remaining:
                    break
                path.append(c)
                backtrack(i, remaining - c)
                path.pop()

        backtrack(0, target)
        return result
