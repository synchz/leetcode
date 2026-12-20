// 199. Binary Tree Right Side View
// https://leetcode.com/problems/binary-tree-right-side-view/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Use BFS with a queue to traverse the binary tree level by level from left
//   to right. For each level, process all nodes currently in the queue and
//   enqueue their non-null children. The last node processed at each level is
//   the rightmost visible node, so append its value to the result list.
//
// Complexity: O(n) time, O(w) space where w is the maximum width of the tree

/**
 * Definition for a binary tree node.
 * class TreeNode(var `val`: Int = 0) {
 *     var left: TreeNode? = null
 *     var right: TreeNode? = null
 * }
 */

class Solution {
    fun rightSideView(root: TreeNode?): List<Int> {
        if (root == null) return emptyList()
        val result = mutableListOf<Int>()
        val queue = ArrayDeque<TreeNode>()
        queue.addLast(root)
        while (queue.isNotEmpty()) {
            val levelSize = queue.size
            for (i in 0 until levelSize) {
                val node = queue.removeFirst()
                if (i == levelSize - 1) {
                    result.add(node.`val`)
                }
                node.left?.let { queue.addLast(it) }
                node.right?.let { queue.addLast(it) }
            }
        }
        return result
    }
}
