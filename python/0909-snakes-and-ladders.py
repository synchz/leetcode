# 909. Snakes and Ladders
# https://leetcode.com/problems/snakes-and-ladders/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Treat the board as squares 1..n*n and map each square number to its row and
#   column, accounting for the boustrophedon (alternating) row direction. Run a
#   BFS from square 1 where each move rolls 1 to 6 and follows a snake or ladder
#   if the landing square has one. The first time n*n is reached gives the
#   minimum number of moves, or -1 if it is never reached.
#
# Complexity: O(n^2) time, O(n^2) space

from collections import deque
from typing import List


class Solution:
    def snakesAndLadders(self, board: List[List[int]]) -> int:
        n = len(board)
        target = n * n

        def cell(k):
            r, c = divmod(k - 1, n)
            row = n - 1 - r
            col = c if r % 2 == 0 else n - 1 - c
            return row, col

        dist = [-1] * (target + 1)
        dist[1] = 0
        q = deque([1])
        while q:
            cur = q.popleft()
            if cur == target:
                return dist[cur]
            for nxt in range(cur + 1, min(cur + 6, target) + 1):
                r, c = cell(nxt)
                dest = board[r][c] if board[r][c] != -1 else nxt
                if dist[dest] == -1:
                    dist[dest] = dist[cur] + 1
                    q.append(dest)
        return -1
