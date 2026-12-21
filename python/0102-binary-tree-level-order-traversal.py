# 102. Binary Tree Level Order Traversal
# https://leetcode.com/problems/binary-tree-level-order-traversal/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Use BFS with a queue to traverse the binary tree level by level from left
#   to right. At each step, snapshot the current queue size to process all
#   nodes belonging to the current level, collect their values into a list,
#   and enqueue their non-null children for the next level.
#
# Complexity: O(n) time, O(n) space

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from collections import deque


class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if not root:
            return []
        res = []
        queue = deque([root])
        while queue:
            level = []
            for _ in range(len(queue)):
                node = queue.popleft()
                level.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            res.append(level)
        return res
