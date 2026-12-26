# 211. Design Add and Search Words Data Structure
# https://leetcode.com/problems/design-add-and-search-words-data-structure/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Store words in a trie where each node has 26 child slots and an end flag.
#   addWord walks the letters and creates missing nodes. search runs a DFS by
#   index: a letter follows its one child, while a dot tries every non null
#   child, and the word matches if any path ends on a node with the end flag.
#
# Complexity: O(L) time for addWord, O(26^D * L) worst case for search where D is the number of dots, O(N * L) space total


class TrieNode:
    def __init__(self):
        self.children = [None] * 26
        self.is_end = False


class WordDictionary:
    def __init__(self):
        self.root = TrieNode()

    def addWord(self, word: str) -> None:
        node = self.root
        for ch in word:
            idx = ord(ch) - ord("a")
            if node.children[idx] is None:
                node.children[idx] = TrieNode()
            node = node.children[idx]
        node.is_end = True

    def search(self, word: str) -> bool:
        return self._dfs(word, 0, self.root)

    def _dfs(self, word: str, i: int, node: TrieNode) -> bool:
        if i == len(word):
            return node.is_end
        ch = word[i]
        if ch == ".":
            for child in node.children:
                if child is not None and self._dfs(word, i + 1, child):
                    return True
            return False
        nxt = node.children[ord(ch) - ord("a")]
        if nxt is None:
            return False
        return self._dfs(word, i + 1, nxt)
