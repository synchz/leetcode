# 433. Minimum Genetic Mutation
# https://leetcode.com/problems/minimum-genetic-mutation/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Put the valid mutations from bank into a hash set and run BFS from
#   startGene. At each step, try changing every position to each of A, C, G, T,
#   and enqueue unseen valid genes with step count incremented by one. The first
#   time endGene is dequeued gives the minimum mutations, or -1 if unreachable.
#
# Complexity: O(B * L) time, O(B * L) space where B is bank size and L is gene length (8)

from collections import deque
from typing import List


class Solution:
    def minMutation(self, startGene: str, endGene: str, bank: List[str]) -> int:
        if startGene == endGene:
            return 0
        valid = set(bank)
        if endGene not in valid:
            return -1

        queue = deque([(startGene, 0)])
        visited = {startGene}

        while queue:
            curr, steps = queue.popleft()
            if curr == endGene:
                return steps

            for i in range(len(curr)):
                for g in "ACGT":
                    if g == curr[i]:
                        continue
                    nxt = curr[:i] + g + curr[i + 1:]
                    if nxt in valid and nxt not in visited:
                        visited.add(nxt)
                        queue.append((nxt, steps + 1))

        return -1
