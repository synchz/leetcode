# 127. Word Ladder
# https://leetcode.com/problems/word-ladder/
# Difficulty: Hard
# List: Top Interview 150
#
# Approach:
#   Put wordList into a hash set and return 0 if endWord is missing.
#   Run BFS from beginWord, starting the length at 1. For each word, change
#   every position to every letter from a to z, and enqueue unseen words that
#   are still in the set, removing them so they are not visited again.
#   The first time endWord is reached, return the current length. If the
#   queue empties first, return 0.
#
# Complexity: O(N * L * 26 * L) time, O(N * L) space, where N is the number of words and L is the word length

from collections import deque


class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: list[str]) -> int:
        words = set(wordList)
        if endWord not in words:
            return 0
        words.discard(beginWord)
        queue = deque([beginWord])
        steps = 1
        letters = "abcdefghijklmnopqrstuvwxyz"
        while queue:
            steps += 1
            for _ in range(len(queue)):
                word = queue.popleft()
                chars = list(word)
                for i in range(len(chars)):
                    original = chars[i]
                    for c in letters:
                        if c == original:
                            continue
                        chars[i] = c
                        candidate = "".join(chars)
                        if candidate in words:
                            if candidate == endWord:
                                return steps
                            words.remove(candidate)
                            queue.append(candidate)
                    chars[i] = original
        return 0
