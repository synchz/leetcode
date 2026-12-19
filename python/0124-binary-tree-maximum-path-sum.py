# 124. Binary Tree Maximum Path Sum
# https://leetcode.com/problems/binary-tree-maximum-path-sum/
# Difficulty: Hard
# List: Top Interview 150
#
# Approach:
#   Collect nodes in preorder with an explicit stack, then walk that list backwards
#   so children are always handled before their parent. For each node, the best
#   downward gain from a child is clamped at 0. The path bending at the node is
#   val + left + right, and the gain passed up is val + max(left, right).
#
# Complexity: time O(n), space O(n)

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
        order = []
        stack = [root]
        while stack:
            node = stack.pop()
            order.append(node)
            if node.left:
                stack.append(node.left)
            if node.right:
                stack.append(node.right)
        gain = {}
        best = float("-inf")
        for node in reversed(order):
            left = max(gain.get(node.left, 0), 0)
            right = max(gain.get(node.right, 0), 0)
            best = max(best, node.val + left + right)
            gain[node] = node.val + max(left, right)
        return best
