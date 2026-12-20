# 236. Lowest Common Ancestor of a Binary Tree
# https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   BFS from the root, recording each node's parent, until both p and q are seen.
#   Collect p and all its ancestors into a set, then walk up from q until reaching
#   a node in that set. Iterative, so deep skewed trees are fine.
#
# Complexity: O(n) time, O(n) space

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, x):
#         self.val = x
#         self.left = None
#         self.right = None

class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        parent = {root: None}
        queue = deque([root])
        while p not in parent or q not in parent:
            node = queue.popleft()
            for child in (node.left, node.right):
                if child:
                    parent[child] = node
                    queue.append(child)

        ancestors = set()
        node = p
        while node:
            ancestors.add(node)
            node = parent[node]
        node = q
        while node not in ancestors:
            node = parent[node]
        return node
