# 6. Zigzag Conversion
# https://leetcode.com/problems/zigzag-conversion/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Keep one string per row and walk down and up the rows, bouncing at the
#   first and last row. Append each character to its current row, then join
#   the rows.
#
# Complexity: time O(n), space O(n)

class Solution:
    def convert(self, s: str, numRows: int) -> str:
        if numRows == 1 or numRows >= len(s):
            return s
        rows = [""] * numRows
        row = 0
        step = 1
        for ch in s:
            rows[row] += ch
            if row == 0:
                step = 1
            elif row == numRows - 1:
                step = -1
            row += step
        return "".join(rows)
