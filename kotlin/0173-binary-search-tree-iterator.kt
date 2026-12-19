// 173. Binary Search Tree Iterator
// https://leetcode.com/problems/binary-search-tree-iterator/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep a stack holding the path of left children that are still unvisited.
//   next() pops the top node, which is the smallest remaining value, then pushes
//   the left spine of its right subtree. hasNext() just checks the stack.
//
// Complexity: next() and hasNext() amortized O(1) time, O(h) space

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
class BSTIterator(root: TreeNode?) {
    private val stack = ArrayDeque<TreeNode>()

    init {
        pushLeft(root)
    }

    fun next(): Int {
        val node = stack.removeLast()
        pushLeft(node.right)
        return node.`val`
    }

    fun hasNext(): Boolean {
        return stack.isNotEmpty()
    }

    private fun pushLeft(start: TreeNode?) {
        var node = start
        while (node != null) {
            stack.add(node)
            node = node.left
        }
    }
}

/**
 * Your BSTIterator object will be instantiated and called as such:
 * var obj = BSTIterator(root)
 * var param_1 = obj.next()
 * var param_2 = obj.hasNext()
 */
