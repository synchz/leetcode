# 289. Game of Life
# https://leetcode.com/problems/game-of-life/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Encode the next state in the same board: bit 2 holds the next state
#   and bit 1 the current one. Count live neighbours using the current bit,
#   then shift every cell right once to get the new board.
#
# Complexity: time O(m*n), space O(1) extra

from typing import List


class Solution:
    def gameOfLife(self, board: List[List[int]]) -> None:
        m, n = len(board), len(board[0])
        for i in range(m):
            for j in range(n):
                live = 0
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        if di == 0 and dj == 0:
                            continue
                        x, y = i + di, j + dj
                        if 0 <= x < m and 0 <= y < n:
                            live += board[x][y] & 1
                if board[i][j] == 1 and live in (2, 3):
                    board[i][j] = 3
                elif board[i][j] == 0 and live == 3:
                    board[i][j] = 2
        for i in range(m):
            for j in range(n):
                board[i][j] >>= 1
