# 106. Construct Binary Tree from Inorder and Postorder Traversal
# https://leetcode.com/problems/construct-binary-tree-from-inorder-and-postorder-traversal/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Reading postorder from the back, each value is the root of the current subtree.
#   Find its position in inorder with a hash map; values to its right form the right
#   subtree and values to its left the left subtree. Recurse right first, then left.
#
# Complexity: time O(n), space O(n)

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def buildTree(self, inorder: List[int], postorder: List[int]) -> Optional[TreeNode]:
        index = {v: i for i, v in enumerate(inorder)}
        post = len(postorder) - 1

        def build(lo, hi):
            nonlocal post
            if lo > hi:
                return None
            v = postorder[post]
            post -= 1
            root = TreeNode(v)
            mid = index[v]
            root.right = build(mid + 1, hi)
            root.left = build(lo, mid - 1)
            return root

        return build(0, len(inorder) - 1)
