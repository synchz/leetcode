// 133. Clone Graph
// https://leetcode.com/problems/clone-graph/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Run iterative BFS from the start node with a hashmap from each original node to
//   its clone. When a neighbor is seen for the first time, create its clone, record it
//   and enqueue it. For every dequeued node, append the clones of its neighbors to its
//   own clone's neighbor list.
//
// Complexity: O(V+E) time, O(V) space

// LeetCode provides:
// class Node(var `val`: Int) { var neighbors: ArrayList<Node?> = ArrayList<Node?>() }

class Solution {
    fun cloneGraph(node: Node?): Node? {
        if (node == null) return null
        val clones = HashMap<Node, Node>()
        clones[node] = Node(node.`val`)
        val queue = ArrayDeque<Node>()
        queue.addLast(node)

        while (queue.isNotEmpty()) {
            val cur = queue.removeFirst()
            val curClone = clones[cur]!!
            for (nb in cur.neighbors) {
                if (nb == null) continue
                if (nb !in clones) {
                    clones[nb] = Node(nb.`val`)
                    queue.addLast(nb)
                }
                curClone.neighbors.add(clones[nb])
            }
        }
        return clones[node]
    }
}
