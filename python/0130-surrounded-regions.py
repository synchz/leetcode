# 130. Surrounded Regions
# https://leetcode.com/problems/surrounded-regions/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Any 'O' connected to the grid border cannot be captured. Run iterative BFS from
#   every 'O' on the four borders and mark reachable 'O' cells as safe ('#'). Then
#   scan the board to flip remaining 'O' cells to 'X' and restore '#' back to 'O'.
#
# Complexity: O(m*n) time, O(m*n) space in the worst case

from collections import deque

class Solution:
    def solve(self, board: List[List[str]]) -> None:
        if not board or not board[0]:
            return
        rows, cols = len(board), len(board[0])
        queue = deque()

        def mark(r: int, c: int) -> None:
            if board[r][c] == "O":
                board[r][c] = "#"
                queue.append((r, c))

        for r in range(rows):
            mark(r, 0)
            mark(r, cols - 1)
        for c in range(cols):
            mark(0, c)
            mark(rows - 1, c)

        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] == "O":
                    board[nr][nc] = "#"
                    queue.append((nr, nc))

        for r in range(rows):
            for c in range(cols):
                if board[r][c] == "O":
                    board[r][c] = "X"
                elif board[r][c] == "#":
                    board[r][c] = "O"
