# 399. Evaluate Division
# https://leetcode.com/problems/evaluate-division/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Build a weighted graph where each equation a / b = v adds an edge a -> b with
#   weight v and an edge b -> a with weight 1 / v. For each query, run a BFS from
#   the first variable multiplying edge weights along the path; the product when
#   the second variable is reached is the answer. Return -1.0 if either variable
#   is unknown or no path connects them.
#
# Complexity: O(Q * (V + E)) time, O(V + E) space

from collections import defaultdict, deque
from typing import List


class Solution:
    def calcEquation(self, equations: List[List[str]], values: List[float], queries: List[List[str]]) -> List[float]:
        graph = defaultdict(list)
        for (a, b), v in zip(equations, values):
            graph[a].append((b, v))
            graph[b].append((a, 1.0 / v))

        def bfs(src, dst):
            if src not in graph or dst not in graph:
                return -1.0
            q = deque([(src, 1.0)])
            seen = {src}
            while q:
                node, prod = q.popleft()
                if node == dst:
                    return prod
                for nxt, w in graph[node]:
                    if nxt not in seen:
                        seen.add(nxt)
                        q.append((nxt, prod * w))
            return -1.0

        return [bfs(a, b) for a, b in queries]
