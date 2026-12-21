// 230. Kth Smallest Element in a BST
// https://leetcode.com/problems/kth-smallest-element-in-a-bst/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Run an iterative inorder traversal of the BST with a stack. Inorder visits
//   values in ascending order, so the k-th node popped from the stack is the
//   k-th smallest value. Stop as soon as k nodes have been popped.
//
// Complexity: O(n) time, O(h) space where h is the height of the tree

class Solution {
    fun kthSmallest(root: TreeNode?, k: Int): Int {
        val stack = ArrayDeque<TreeNode>()
        var node = root
        var left = k
        while (stack.isNotEmpty() || node != null) {
            while (node != null) {
                stack.addLast(node)
                node = node.left
            }
            val cur = stack.removeLast()
            left--
            if (left == 0) return cur.`val`
            node = cur.right
        }
        return -1
    }
}
