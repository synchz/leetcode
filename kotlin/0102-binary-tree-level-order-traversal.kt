// 102. Binary Tree Level Order Traversal
// https://leetcode.com/problems/binary-tree-level-order-traversal/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Use BFS with a queue to traverse the binary tree level by level from left
//   to right. At each step, snapshot the current queue size to process all
//   nodes belonging to the current level, collect their values into a list,
//   and enqueue their non-null children for the next level.
//
// Complexity: O(n) time, O(n) space

/**
 * Definition for a binary tree node.
 * class TreeNode(var `val`: Int = 0) {
 *     var left: TreeNode? = null
 *     var right: TreeNode? = null
 * }
 */

class Solution {
    fun levelOrder(root: TreeNode?): List<List<Int>> {
        if (root == null) return emptyList()
        val res = mutableListOf<List<Int>>()
        val queue = ArrayDeque<TreeNode>()
        queue.addLast(root)
        while (queue.isNotEmpty()) {
            val size = queue.size
            val level = ArrayList<Int>(size)
            for (i in 0 until size) {
                val node = queue.removeFirst()
                level.add(node.`val`)
                node.left?.let { queue.addLast(it) }
                node.right?.let { queue.addLast(it) }
            }
            res.add(level)
        }
        return res
    }
}
