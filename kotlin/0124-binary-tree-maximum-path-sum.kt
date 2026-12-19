// 124. Binary Tree Maximum Path Sum
// https://leetcode.com/problems/binary-tree-maximum-path-sum/
// Difficulty: Hard
// List: Top Interview 150
//
// Approach:
//   Collect nodes in preorder with an explicit stack, then walk that list backwards
//   so children are always handled before their parent. For each node, the best
//   downward gain from a child is clamped at 0. The path bending at the node is
//   val + left + right, and the gain passed up is val + max(left, right).
//
// Complexity: time O(n), space O(n)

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
    fun maxPathSum(root: TreeNode?): Int {
        if (root == null) return 0
        val order = ArrayList<TreeNode>()
        val stack = ArrayDeque<TreeNode>()
        stack.add(root)
        while (stack.isNotEmpty()) {
            val node = stack.removeLast()
            order.add(node)
            node.left?.let { stack.add(it) }
            node.right?.let { stack.add(it) }
        }
        val gain = HashMap<TreeNode, Int>()
        var best = Int.MIN_VALUE
        for (i in order.indices.reversed()) {
            val node = order[i]
            val left = maxOf(gain[node.left] ?: 0, 0)
            val right = maxOf(gain[node.right] ?: 0, 0)
            best = maxOf(best, node.`val` + left + right)
            gain[node] = node.`val` + maxOf(left, right)
        }
        return best
    }
}
