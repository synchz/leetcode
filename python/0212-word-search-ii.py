# 212. Word Search II
# https://leetcode.com/problems/word-search-ii/
# Difficulty: Hard
# List: Top Interview 150
#
# Approach:
#   Build a trie of all words, storing the full word on the node where it ends.
#   DFS from every cell, following the child for the cell's letter and stopping
#   when it is missing. Cells are marked '#' while on the path and restored after.
#   When a node holds a word, add it and clear it so it is not added twice.
#
# Complexity: O(M * N * 4 * 3^(L - 1)) time, O(W * L) space, where M x N is the board, L is the max word length and W is the number of words

from typing import List


class TrieNode:
    def __init__(self):
        self.children = [None] * 26
        self.word = None


class Solution:
    def findWords(self, board: List[List[str]], words: List[str]) -> List[str]:
        root = TrieNode()
        for w in words:
            node = root
            for ch in w:
                idx = ord(ch) - ord("a")
                if node.children[idx] is None:
                    node.children[idx] = TrieNode()
                node = node.children[idx]
            node.word = w

        rows, cols = len(board), len(board[0])
        result = []

        def dfs(r: int, c: int, parent: TrieNode) -> None:
            if r < 0 or c < 0 or r >= rows or c >= cols:
                return
            ch = board[r][c]
            if ch == "#":
                return
            node = parent.children[ord(ch) - ord("a")]
            if node is None:
                return
            if node.word is not None:
                result.append(node.word)
                node.word = None
            board[r][c] = "#"
            dfs(r + 1, c, node)
            dfs(r - 1, c, node)
            dfs(r, c + 1, node)
            dfs(r, c - 1, node)
            board[r][c] = ch

        for r in range(rows):
            for c in range(cols):
                dfs(r, c, root)
        return result
