// 106. Construct Binary Tree from Inorder and Postorder Traversal
// https://leetcode.com/problems/construct-binary-tree-from-inorder-and-postorder-traversal/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Reading postorder from the back, each value is the root of the current subtree.
//   Find its position in inorder with a hash map; values to its right form the right
//   subtree and values to its left the left subtree. Recurse right first, then left.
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
    private var post = 0
    private lateinit var postorder: IntArray
    private val index = HashMap<Int, Int>()

    fun buildTree(inorder: IntArray, postorder: IntArray): TreeNode? {
        this.postorder = postorder
        post = postorder.size - 1
        index.clear()
        for (i in inorder.indices) index[inorder[i]] = i
        return build(0, inorder.size - 1)
    }

    private fun build(lo: Int, hi: Int): TreeNode? {
        if (lo > hi) return null
        val v = postorder[post--]
        val root = TreeNode(v)
        val mid = index[v]!!
        root.right = build(mid + 1, hi)
        root.left = build(lo, mid - 1)
        return root
    }
}
