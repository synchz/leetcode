// 146. LRU Cache
// https://leetcode.com/problems/lru-cache/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep a hash map from key to node in a doubly linked list with dummy head and
//   tail. The node right after head is the most recently used, the one before tail
//   the least. get and put move the touched node to the front; when put goes over
//   capacity, drop the node before tail and remove its key from the map.
//
// Complexity: time O(1) average per get and put, space O(capacity)

class LRUCache(private val capacity: Int) {
    private class Node(val key: Int, var value: Int) {
        var prev: Node? = null
        var next: Node? = null
    }

    private val map = HashMap<Int, Node>()
    private val head = Node(0, 0)
    private val tail = Node(0, 0)

    init {
        head.next = tail
        tail.prev = head
    }

    private fun remove(node: Node) {
        node.prev!!.next = node.next
        node.next!!.prev = node.prev
    }

    private fun addFront(node: Node) {
        node.prev = head
        node.next = head.next
        head.next!!.prev = node
        head.next = node
    }

    fun get(key: Int): Int {
        val node = map[key] ?: return -1
        remove(node)
        addFront(node)
        return node.value
    }

    fun put(key: Int, value: Int) {
        val existing = map[key]
        if (existing != null) {
            existing.value = value
            remove(existing)
            addFront(existing)
            return
        }
        val node = Node(key, value)
        map[key] = node
        addFront(node)
        if (map.size > capacity) {
            val lru = tail.prev!!
            remove(lru)
            map.remove(lru.key)
        }
    }
}

/**
 * Your LRUCache object will be instantiated and called as such:
 * var obj = LRUCache(capacity)
 * var param_1 = obj.get(key)
 * obj.put(key,value)
 */
