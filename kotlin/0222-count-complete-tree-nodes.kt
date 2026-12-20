// 222. Count Complete Tree Nodes
// https://leetcode.com/problems/count-complete-tree-nodes/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   At each node, measure the left spine height of its left and right subtrees.
//   If they match, the left subtree is perfect, so add it plus the node and move
//   right. Otherwise the right subtree is perfect one level shorter, so add it plus
//   the node and move left. Each step drops a level and costs O(log n) to measure.
//
// Complexity: O(log^2 n) time, O(1) space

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
    fun countNodes(root: TreeNode?): Int {
        var count = 0
        var node = root
        while (node != null) {
            val leftHeight = height(node.left)
            val rightHeight = height(node.right)
            if (leftHeight == rightHeight) {
                count += 1 shl leftHeight
                node = node.right
            } else {
                count += 1 shl rightHeight
                node = node.left
            }
        }
        return count
    }

    private fun height(start: TreeNode?): Int {
        var h = 0
        var node = start
        while (node != null) {
            h++
            node = node.left
        }
        return h
    }
}
