// 98. Validate Binary Search Tree
// https://leetcode.com/problems/validate-binary-search-tree/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Run an iterative inorder traversal with a stack and remember the previously
//   visited value. In a valid BST inorder values are strictly increasing, so if
//   any value is not greater than the previous one, the tree is invalid.
//
// Complexity: O(n) time, O(h) space where h is the height of the tree

class Solution {
    fun isValidBST(root: TreeNode?): Boolean {
        val stack = ArrayDeque<TreeNode>()
        var node = root
        var prev: Int? = null
        while (stack.isNotEmpty() || node != null) {
            while (node != null) {
                stack.addLast(node)
                node = node.left
            }
            val cur = stack.removeLast()
            if (prev != null && cur.`val` <= prev) return false
            prev = cur.`val`
            node = cur.right
        }
        return true
    }
}
