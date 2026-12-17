// 105. Construct Binary Tree from Preorder and Inorder Traversal
// https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   The next value in preorder is always the root of the current subtree. Look up
//   its position in inorder with a hash map; everything left of it forms the left
//   subtree and everything right of it the right subtree. Recurse left then right.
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
    private var pre = 0
    private lateinit var preorder: IntArray
    private val index = HashMap<Int, Int>()

    fun buildTree(preorder: IntArray, inorder: IntArray): TreeNode? {
        this.preorder = preorder
        pre = 0
        index.clear()
        for (i in inorder.indices) index[inorder[i]] = i
        return build(0, inorder.size - 1)
    }

    private fun build(lo: Int, hi: Int): TreeNode? {
        if (lo > hi) return null
        val v = preorder[pre++]
        val root = TreeNode(v)
        val mid = index[v]!!
        root.left = build(lo, mid - 1)
        root.right = build(mid + 1, hi)
        return root
    }
}
