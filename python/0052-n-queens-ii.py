# 52. N-Queens II
# https://leetcode.com/problems/n-queens-ii/
# Difficulty: Hard
# List: Top Interview 150
#
# Approach:
#   Backtrack row by row, tracking used columns and both diagonals in boolean
#   arrays (row - col + n - 1 and row + col index the diagonals). Place a queen
#   only where its column and diagonals are free, recurse to the next row, then
#   undo. Each time all n rows are filled, count one solution.
#
# Complexity: O(n!) time, O(n) space

class Solution:
    def totalNQueens(self, n: int) -> int:
        cols = [False] * n
        diag = [False] * (2 * n - 1)
        anti = [False] * (2 * n - 1)
        count = 0

        def backtrack(row: int) -> None:
            nonlocal count
            if row == n:
                count += 1
                return
            for col in range(n):
                d = row - col + n - 1
                a = row + col
                if cols[col] or diag[d] or anti[a]:
                    continue
                cols[col] = diag[d] = anti[a] = True
                backtrack(row + 1)
                cols[col] = diag[d] = anti[a] = False

        backtrack(0)
        return count
