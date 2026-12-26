// 211. Design Add and Search Words Data Structure
// https://leetcode.com/problems/design-add-and-search-words-data-structure/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Store words in a trie where each node has 26 child slots and an end flag.
//   addWord walks the letters and creates missing nodes. search runs a DFS by
//   index: a letter follows its one child, while a dot tries every non null
//   child, and the word matches if any path ends on a node with the end flag.
//
// Complexity: O(L) time for addWord, O(26^D * L) worst case for search where D is the number of dots, O(N * L) space total

class WordDictionary() {
    private class TrieNode {
        val children = arrayOfNulls<TrieNode>(26)
        var isEnd = false
    }

    private val root = TrieNode()

    fun addWord(word: String) {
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

    fun search(word: String): Boolean {
        return dfs(word, 0, root)
    }

    private fun dfs(word: String, i: Int, node: TrieNode): Boolean {
        if (i == word.length) return node.isEnd
        val ch = word[i]
        if (ch == '.') {
            for (child in node.children) {
                if (child != null && dfs(word, i + 1, child)) return true
            }
            return false
        }
        val next = node.children[ch - 'a'] ?: return false
        return dfs(word, i + 1, next)
    }
}
