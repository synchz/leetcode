// 129. Sum Root to Leaf Numbers
// https://leetcode.com/problems/sum-root-to-leaf-numbers/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Do a preorder walk with an explicit stack of (node, number so far). Each step
//   appends the node's digit with num * 10 + val. When a node has no children, its
//   number is complete and gets added to the total.
//
// Complexity: time O(n), space O(h)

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
    fun sumNumbers(root: TreeNode?): Int {
        if (root == null) return 0
        var total = 0
        val stack = ArrayDeque<Pair<TreeNode, Int>>()
        stack.add(Pair(root, 0))
        while (stack.isNotEmpty()) {
            val (node, prev) = stack.removeLast()
            val num = prev * 10 + node.`val`
            val left = node.left
            val right = node.right
            if (left == null && right == null) total += num
            if (right != null) stack.add(Pair(right, num))
            if (left != null) stack.add(Pair(left, num))
        }
        return total
    }
}
