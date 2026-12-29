# 79. Word Search
# https://leetcode.com/problems/word-search/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Start a depth-first search from every cell that matches word[0]. While a
#   cell is on the current path, mark it as used and try its four neighbors for
#   the next character, then restore it on the way back. Return true as soon as
#   the whole word is matched.
#
# Complexity: O(m * n * 3^L) time, O(L) auxiliary space for the recursion

class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        rows = len(board)
        cols = len(board[0])

        def dfs(r: int, c: int, i: int) -> bool:
            if i == len(word):
                return True
            if r < 0 or r >= rows or c < 0 or c >= cols or board[r][c] != word[i]:
                return False
            saved = board[r][c]
            board[r][c] = "#"
            found = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or
                     dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))
            board[r][c] = saved
            return found

        for r in range(rows):
            for c in range(cols):
                if board[r][c] == word[0] and dfs(r, c, 0):
                    return True
        return False
