// 236. Lowest Common Ancestor of a Binary Tree
// https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   BFS from the root, recording each node's parent, until both p and q are seen.
//   Collect p and all its ancestors into a set, then walk up from q until reaching
//   a node in that set. Iterative, so deep skewed trees are fine.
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
    fun lowestCommonAncestor(root: TreeNode?, p: TreeNode?, q: TreeNode?): TreeNode? {
        if (root == null) return null
        val parent = HashMap<TreeNode, TreeNode?>()
        parent[root] = null
        val queue = ArrayDeque<TreeNode>()
        queue.add(root)
        while (p !in parent || q !in parent) {
            val node = queue.removeFirst()
            node.left?.let { parent[it] = node; queue.add(it) }
            node.right?.let { parent[it] = node; queue.add(it) }
        }

        val ancestors = HashSet<TreeNode>()
        var node = p
        while (node != null) {
            ancestors.add(node)
            node = parent[node]
        }
        node = q
        while (node !in ancestors) {
            node = parent[node]
        }
        return node
    }
}
