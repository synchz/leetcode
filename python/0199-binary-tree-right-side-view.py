# 199. Binary Tree Right Side View
# https://leetcode.com/problems/binary-tree-right-side-view/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Use BFS with a queue to traverse the binary tree level by level from left
#   to right. For each level, process all nodes currently in the queue and
#   enqueue their non-null children. The last node processed at each level is
#   the rightmost visible node, so append its value to the result list.
#
# Complexity: O(n) time, O(w) space where w is the maximum width of the tree

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from collections import deque


class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        if not root:
            return []
        result = []
        queue = deque([root])
        while queue:
            level_size = len(queue)
            for i in range(level_size):
                node = queue.popleft()
                if i == level_size - 1:
                    result.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
        return result
