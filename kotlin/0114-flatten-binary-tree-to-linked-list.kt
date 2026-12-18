// 114. Flatten Binary Tree to Linked List
// https://leetcode.com/problems/flatten-binary-tree-to-linked-list/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Walk down the right pointers. When a node has a left subtree, find the rightmost
//   node of that subtree and hang the node's right subtree there, then move the left
//   subtree over to the right and clear left. This keeps preorder and uses no stack.
//
// Complexity: time O(n), space O(1)

/**
 * Example:
 * var ti = TreeNode(5)
 * var v = ti.`val`
 * Definition for a binary tree node.
 * class TreeNode(var `val`: Int) {
 *     var left: TreeNode? = null
 *     var right: TreeNode? = null
 * }
 */
class Solution {
    fun flatten(root: TreeNode?): Unit {
        var cur = root
        while (cur != null) {
            val left = cur.left
            if (left != null) {
                var last: TreeNode = left
                while (last.right != null) last = last.right!!
                last.right = cur.right
                cur.right = left
                cur.left = null
            }
            cur = cur.right
        }
    }
}
