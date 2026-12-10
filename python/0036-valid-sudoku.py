# 36. Valid Sudoku
# https://leetcode.com/problems/valid-sudoku/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Track what each row, column and 3x3 box has already seen using sets.
#   Walk every filled cell and fail if its digit repeats in any of the three.
#   Box index is (row / 3) * 3 + col / 3.
#
# Complexity: time O(81), space O(81)

from typing import List


class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        for r in range(9):
            for c in range(9):
                ch = board[r][c]
                if ch == '.':
                    continue
                b = (r // 3) * 3 + c // 3
                if ch in rows[r] or ch in cols[c] or ch in boxes[b]:
                    return False
                rows[r].add(ch)
                cols[c].add(ch)
                boxes[b].add(ch)
        return True
