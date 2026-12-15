// 138. Copy List with Random Pointer
// https://leetcode.com/problems/copy-list-with-random-pointer/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Make one pass to create a copy of every node in a hash map keyed by the
//   original node. Make a second pass to wire next and random on each copy by
//   looking up the mapped nodes.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun copyRandomList(node: Node?): Node? {
        if (node == null) return null
        val map = HashMap<Node, Node>()
        var cur = node
        while (cur != null) {
            map[cur] = Node(cur.`val`)
            cur = cur.next
        }
        cur = node
        while (cur != null) {
            val copy = map[cur]!!
            copy.next = cur.next?.let { map[it] }
            copy.random = cur.random?.let { map[it] }
            cur = cur.next
        }
        return map[node]
    }
}
