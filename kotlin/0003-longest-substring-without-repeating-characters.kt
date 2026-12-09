// 3. Longest Substring Without Repeating Characters
// https://leetcode.com/problems/longest-substring-without-repeating-characters/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Slide a window over the string and remember the last index of each
//   character. When the current character was seen inside the window, move
//   the left edge to just after that earlier occurrence. Track the longest
//   window seen.
//
// Complexity: time O(n), space O(min(n, alphabet))

class Solution {
    fun lengthOfLongestSubstring(s: String): Int {
        val last = HashMap<Char, Int>()
        var left = 0
        var best = 0
        for (right in s.indices) {
            val c = s[right]
            val prev = last[c]
            if (prev != null && prev >= left) {
                left = prev + 1
            }
            last[c] = right
            best = maxOf(best, right - left + 1)
        }
        return best
    }
}
