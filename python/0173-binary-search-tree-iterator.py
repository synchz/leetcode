# 173. Binary Search Tree Iterator
# https://leetcode.com/problems/binary-search-tree-iterator/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Keep a stack holding the path of left children that are still unvisited.
#   next() pops the top node, which is the smallest remaining value, then pushes
#   the left spine of its right subtree. hasNext() just checks the stack.
#
# Complexity: next() and hasNext() amortized O(1) time, O(h) space

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class BSTIterator:

    def __init__(self, root: Optional[TreeNode]):
        self.stack = []
        self._push_left(root)

    def next(self) -> int:
        node = self.stack.pop()
        self._push_left(node.right)
        return node.val

    def hasNext(self) -> bool:
        return bool(self.stack)

    def _push_left(self, node):
        while node:
            self.stack.append(node)
            node = node.left


# Your BSTIterator object will be instantiated and called as such:
# obj = BSTIterator(root)
# param_1 = obj.next()
# param_2 = obj.hasNext()
