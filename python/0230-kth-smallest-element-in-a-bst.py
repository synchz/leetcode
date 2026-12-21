# 230. Kth Smallest Element in a BST
# https://leetcode.com/problems/kth-smallest-element-in-a-bst/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Run an iterative inorder traversal of the BST with a stack. Inorder visits
#   values in ascending order, so the k-th node popped from the stack is the
#   k-th smallest value. Stop as soon as k nodes have been popped.
#
# Complexity: O(n) time, O(h) space where h is the height of the tree

class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack = []
        node = root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            k -= 1
            if k == 0:
                return node.val
            node = node.right
        return -1
