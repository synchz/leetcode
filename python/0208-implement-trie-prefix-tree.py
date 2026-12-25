# 208. Implement Trie (Prefix Tree)
# https://leetcode.com/problems/implement-trie-prefix-tree/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Each TrieNode holds a 26-slot array for lowercase letters a to z and a
#   boolean flag marking whether a word ends at that node. insert walks from
#   the root, creating missing child nodes along the way, and marks the final
#   node as an end of word. A shared find helper walks the characters of a
#   word or prefix and returns the final node or null; search checks that the
#   node exists and has the end flag set, while startsWith only checks that
#   the node exists.
#
# Complexity: O(L) time per operation, O(N * L) space total, where L is the word or prefix length and N is the number of inserted words


class TrieNode:
    def __init__(self):
        self.children = [None] * 26
        self.is_end = False


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            idx = ord(ch) - ord("a")
            if node.children[idx] is None:
                node.children[idx] = TrieNode()
            node = node.children[idx]
        node.is_end = True

    def _find(self, text: str):
        node = self.root
        for ch in text:
            idx = ord(ch) - ord("a")
            if node.children[idx] is None:
                return None
            node = node.children[idx]
        return node

    def search(self, word: str) -> bool:
        node = self._find(word)
        return node is not None and node.is_end

    def startsWith(self, prefix: str) -> bool:
        return self._find(prefix) is not None
