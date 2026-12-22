// 103. Binary Tree Zigzag Level Order Traversal
// https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Run a BFS with a queue, level by level, and flip a direction flag after each
//   level. On right-to-left levels, reverse the collected values before adding the
//   level to the result.
//
// Complexity: O(n) time, O(n) space

class Solution {
    fun zigzagLevelOrder(root: TreeNode?): List<List<Int>> {
        if (root == null) return emptyList()
        val res = mutableListOf<List<Int>>()
        val queue = ArrayDeque<TreeNode>()
        queue.addLast(root)
        var leftToRight = true
        while (queue.isNotEmpty()) {
            val size = queue.size
            val level = ArrayList<Int>(size)
            for (i in 0 until size) {
                val node = queue.removeFirst()
                level.add(node.`val`)
                node.left?.let { queue.addLast(it) }
                node.right?.let { queue.addLast(it) }
            }
            if (!leftToRight) level.reverse()
            res.add(level)
            leftToRight = !leftToRight
        }
        return res
    }
}
