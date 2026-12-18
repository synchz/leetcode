// 117. Populating Next Right Pointers in Each Node II
// https://leetcode.com/problems/populating-next-right-pointers-in-each-node-ii/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Walk each level from left to right using the next pointers already set on it.
//   While walking, chain the children into the level below behind a dummy head,
//   then move down to the first node of that new chain. No queue is needed.
//
// Complexity: time O(n), space O(1)

/**
 * Definition for a Node.
 * class Node(var `val`: Int) {
 *     var left: Node? = null
 *     var right: Node? = null
 *     var next: Node? = null
 * }
 */

class Solution {
    fun connect(root: Node?): Node? {
        val dummy = Node(0)
        var head = root
        while (head != null) {
            dummy.next = null
            var tail = dummy
            var cur = head
            while (cur != null) {
                cur.left?.let { tail.next = it; tail = it }
                cur.right?.let { tail.next = it; tail = it }
                cur = cur.next
            }
            head = dummy.next
        }
        return root
    }
}
