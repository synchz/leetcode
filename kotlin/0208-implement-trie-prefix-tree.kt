// 208. Implement Trie (Prefix Tree)
// https://leetcode.com/problems/implement-trie-prefix-tree/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Each TrieNode holds a 26-slot array for lowercase letters a to z and a
//   boolean flag marking whether a word ends at that node. insert walks from
//   the root, creating missing child nodes along the way, and marks the final
//   node as an end of word. A shared find helper walks the characters of a
//   word or prefix and returns the final node or null; search checks that the
//   node exists and has the end flag set, while startsWith only checks that
//   the node exists.
//
// Complexity: O(L) time per operation, O(N * L) space total, where L is the word or prefix length and N is the number of inserted words

class Trie() {
    private class TrieNode {
        val children = arrayOfNulls<TrieNode>(26)
        var isEnd = false
    }

    private val root = TrieNode()

    fun insert(word: String) {
        var node = root
        for (ch in word) {
            val idx = ch - 'a'
            if (node.children[idx] == null) {
                node.children[idx] = TrieNode()
            }
            node = node.children[idx]!!
        }
        node.isEnd = true
    }

    private fun find(text: String): TrieNode? {
        var node = root
        for (ch in text) {
            val idx = ch - 'a'
            node = node.children[idx] ?: return null
        }
        return node
    }

    fun search(word: String): Boolean {
        val node = find(word)
        return node != null && node.isEnd
    }

    fun startsWith(prefix: String): Boolean {
        return find(prefix) != null
    }
}
