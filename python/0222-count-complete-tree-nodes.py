# 222. Count Complete Tree Nodes
# https://leetcode.com/problems/count-complete-tree-nodes/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   At each node, measure the left spine height of its left and right subtrees.
#   If they match, the left subtree is perfect, so add it plus the node and move
#   right. Otherwise the right subtree is perfect one level shorter, so add it plus
#   the node and move left. Each step drops a level and costs O(log n) to measure.
#
# Complexity: O(log^2 n) time, O(1) space

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def countNodes(self, root: Optional[TreeNode]) -> int:
        count = 0
        node = root
        while node:
            left_height = self._height(node.left)
            right_height = self._height(node.right)
            if left_height == right_height:
                count += 1 << left_height
                node = node.right
            else:
                count += 1 << right_height
                node = node.left
        return count

    def _height(self, node):
        h = 0
        while node:
            h += 1
            node = node.left
        return h
