# 129. Sum Root to Leaf Numbers
# https://leetcode.com/problems/sum-root-to-leaf-numbers/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Do a preorder walk with an explicit stack of (node, number so far). Each step
#   appends the node's digit with num * 10 + val. When a node has no children, its
#   number is complete and gets added to the total.
#
# Complexity: time O(n), space O(h)

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def sumNumbers(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
        total = 0
        stack = [(root, 0)]
        while stack:
            node, prev = stack.pop()
            num = prev * 10 + node.val
            if not node.left and not node.right:
                total += num
            if node.right:
                stack.append((node.right, num))
            if node.left:
                stack.append((node.left, num))
        return total
