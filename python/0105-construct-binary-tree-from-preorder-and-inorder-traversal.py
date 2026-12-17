# 105. Construct Binary Tree from Preorder and Inorder Traversal
# https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   The next value in preorder is always the root of the current subtree. Look up
#   its position in inorder with a hash map; everything left of it forms the left
#   subtree and everything right of it the right subtree. Recurse left then right.
#
# Complexity: time O(n), space O(n)

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        index = {v: i for i, v in enumerate(inorder)}
        pre = 0

        def build(lo, hi):
            nonlocal pre
            if lo > hi:
                return None
            v = preorder[pre]
            pre += 1
            root = TreeNode(v)
            mid = index[v]
            root.left = build(lo, mid - 1)
            root.right = build(mid + 1, hi)
            return root

        return build(0, len(inorder) - 1)
