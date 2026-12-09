# 30. Substring with Concatenation of All Words
# https://leetcode.com/problems/substring-with-concatenation-of-all-words/
# Difficulty: Hard
# List: Top Interview 150
#
# Approach:
#   All words have the same length, so for each offset below the word length,
#   slide a window over word-sized chunks and count the words inside it.
#   Shrink from the left when a word repeats too often, reset on a chunk that
#   is not a word, and record the left edge when all words are in the window.
#
# Complexity: time O(n * word length), space O(number of words)

from typing import List
class Solution:
    def findSubstring(self, s: str, words: List[str]) -> List[int]:
        word_len = len(words[0])
        word_count = len(words)
        need = {}
        for w in words:
            need[w] = need.get(w, 0) + 1
        result = []
        for start in range(word_len):
            left = start
            seen = {}
            count = 0
            for right in range(start, len(s) - word_len + 1, word_len):
                word = s[right:right + word_len]
                if word not in need:
                    seen.clear()
                    count = 0
                    left = right + word_len
                    continue
                seen[word] = seen.get(word, 0) + 1
                count += 1
                while seen[word] > need[word]:
                    left_word = s[left:left + word_len]
                    seen[left_word] -= 1
                    count -= 1
                    left += word_len
                if count == word_count:
                    result.append(left)
        return result
