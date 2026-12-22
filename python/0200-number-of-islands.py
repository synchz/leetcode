# 0200. Number of Islands
# https://leetcode.com/problems/number-of-islands/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Scan the grid. Each unvisited land cell starts a new island: count it, then flood
#   fill its connected land with an iterative stack, marking cells as water in place
#   so nothing is visited twice.
#
# Complexity: O(m*n) time, O(m*n) space in the worst case

class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        rows, cols = len(grid), len(grid[0])
        count = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "1":
                    continue
                count += 1
                grid[r][c] = "0"
                stack = [(r, c)]
                while stack:
                    x, y = stack.pop()
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == "1":
                            grid[nx][ny] = "0"
                            stack.append((nx, ny))
        return count
