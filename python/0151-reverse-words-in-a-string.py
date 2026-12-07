# 151. Reverse Words in a String
# https://leetcode.com/problems/reverse-words-in-a-string/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Split the string on whitespace, which drops extra spaces, reverse the
#   list of words and join them with a single space.
#
# Complexity: time O(n), space O(n)

class Solution:
    def reverseWords(self, s: str) -> str:
        words = s.split()
        return " ".join(reversed(words))
