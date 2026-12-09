# 76. Minimum Window Substring
# https://leetcode.com/problems/minimum-window-substring/
# Difficulty: Hard
# List: Top Interview 150
#
# Approach:
#   Count the characters needed from t, then grow a window over s from the right.
#   Track how many needed characters are still missing. Once none are missing,
#   shrink from the left while the window stays valid and keep the shortest one.
#
# Complexity: time O(m + n), space O(size of the character set)

class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = {}
        for c in t:
            need[c] = need.get(c, 0) + 1
        missing = len(t)
        left = 0
        best_start = 0
        best_len = len(s) + 1
        for right, c in enumerate(s):
            if need.get(c, 0) > 0:
                missing -= 1
            need[c] = need.get(c, 0) - 1
            while missing == 0:
                if right - left + 1 < best_len:
                    best_len = right - left + 1
                    best_start = left
                left_char = s[left]
                need[left_char] += 1
                if need[left_char] > 0:
                    missing += 1
                left += 1
        return "" if best_len > len(s) else s[best_start:best_start + best_len]
