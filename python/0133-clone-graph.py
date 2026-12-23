# 133. Clone Graph
# https://leetcode.com/problems/clone-graph/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Run iterative BFS from the start node with a hashmap from each original node to
#   its clone. When a neighbor is seen for the first time, create its clone, record it
#   and enqueue it. For every dequeued node, append the clones of its neighbors to its
#   own clone's neighbor list.
#
# Complexity: O(V+E) time, O(V) space

# LeetCode provides:
# class Node:
#     def __init__(self, val = 0, neighbors = None):
#         self.val = val
#         self.neighbors = neighbors if neighbors is not None else []

from collections import deque

class Solution:
    def cloneGraph(self, node: Optional["Node"]) -> Optional["Node"]:
        if node is None:
            return None
        clones = {node: Node(node.val)}
        queue = deque([node])

        while queue:
            cur = queue.popleft()
            cur_clone = clones[cur]
            for nb in cur.neighbors:
                if nb not in clones:
                    clones[nb] = Node(nb.val)
                    queue.append(nb)
                cur_clone.neighbors.append(clones[nb])
        return clones[node]
