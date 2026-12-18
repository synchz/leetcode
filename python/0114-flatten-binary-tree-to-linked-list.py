# 114. Flatten Binary Tree to Linked List
# https://leetcode.com/problems/flatten-binary-tree-to-linked-list/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Walk down the right pointers. When a node has a left subtree, find the rightmost
#   node of that subtree and hang the node's right subtree there, then move the left
#   subtree over to the right and clear left. This keeps preorder and uses no stack.
#
# Complexity: time O(n), space O(1)

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def flatten(self, root: Optional[TreeNode]) -> None:
        """
        Do not return anything, modify root in-place instead.
        """
        cur = root
        while cur:
            if cur.left:
                last = cur.left
                while last.right:
                    last = last.right
                last.right = cur.right
                cur.right = cur.left
                cur.left = None
            cur = cur.right
