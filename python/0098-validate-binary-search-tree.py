# 98. Validate Binary Search Tree
# https://leetcode.com/problems/validate-binary-search-tree/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Run an iterative inorder traversal with a stack and remember the previously
#   visited value. In a valid BST inorder values are strictly increasing, so if
#   any value is not greater than the previous one, the tree is invalid.
#
# Complexity: O(n) time, O(h) space where h is the height of the tree

class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack = []
        node = root
        prev = None
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            if prev is not None and node.val <= prev:
                return False
            prev = node.val
            node = node.right
        return True
