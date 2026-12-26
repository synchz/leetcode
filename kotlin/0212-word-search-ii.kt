// 212. Word Search II
// https://leetcode.com/problems/word-search-ii/
// Difficulty: Hard
// List: Top Interview 150
//
// Approach:
//   Build a trie of all words, storing the full word on the node where it ends.
//   DFS from every cell, following the child for the cell's letter and stopping
//   when it is missing. Cells are marked '#' while on the path and restored after.
//   When a node holds a word, add it and clear it so it is not added twice.
//
// Complexity: O(M * N * 4 * 3^(L - 1)) time, O(W * L) space, where M x N is the board, L is the max word length and W is the number of words

class Solution {
    private class TrieNode {
        val children = arrayOfNulls<TrieNode>(26)
        var word: String? = null
    }

    fun findWords(board: Array<CharArray>, words: Array<String>): List<String> {
        val root = TrieNode()
        for (w in words) {
            var node = root
            for (ch in w) {
                val idx = ch - 'a'
                if (node.children[idx] == null) {
                    node.children[idx] = TrieNode()
                }
                node = node.children[idx]!!
            }
            node.word = w
        }
        val result = mutableListOf<String>()
        for (r in board.indices) {
            for (c in board[0].indices) {
                dfs(board, r, c, root, result)
            }
        }
        return result
    }

    private fun dfs(board: Array<CharArray>, r: Int, c: Int, parent: TrieNode, result: MutableList<String>) {
        if (r < 0 || c < 0 || r >= board.size || c >= board[0].size) return
        val ch = board[r][c]
        if (ch == '#') return
        val node = parent.children[ch - 'a'] ?: return
        node.word?.let {
            result.add(it)
            node.word = null
        }
        board[r][c] = '#'
        dfs(board, r + 1, c, node, result)
        dfs(board, r - 1, c, node, result)
        dfs(board, r, c + 1, node, result)
        dfs(board, r, c - 1, node, result)
        board[r][c] = ch
    }
}
