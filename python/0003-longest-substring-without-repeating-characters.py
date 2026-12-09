# 3. Longest Substring Without Repeating Characters
# https://leetcode.com/problems/longest-substring-without-repeating-characters/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Slide a window over the string and remember the last index of each
#   character. When the current character was seen inside the window, move
#   the left edge to just after that earlier occurrence. Track the longest
#   window seen.
#
# Complexity: time O(n), space O(min(n, alphabet))

class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}
        left = 0
        best = 0
        for right, c in enumerate(s):
            if c in last and last[c] >= left:
                left = last[c] + 1
            last[c] = right
            best = max(best, right - left + 1)
        return best
