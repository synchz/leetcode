// 76. Minimum Window Substring
// https://leetcode.com/problems/minimum-window-substring/
// Difficulty: Hard
// List: Top Interview 150
//
// Approach:
//   Count the characters needed from t, then grow a window over s from the right.
//   Track how many needed characters are still missing. Once none are missing,
//   shrink from the left while the window stays valid and keep the shortest one.
//
// Complexity: time O(m + n), space O(size of the character set)

class Solution {
    fun minWindow(s: String, t: String): String {
        val need = IntArray(128)
        for (c in t) need[c.code]++
        var missing = t.length
        var left = 0
        var bestStart = 0
        var bestLen = s.length + 1
        for (right in s.indices) {
            val c = s[right].code
            if (need[c] > 0) missing--
            need[c]--
            while (missing == 0) {
                if (right - left + 1 < bestLen) {
                    bestLen = right - left + 1
                    bestStart = left
                }
                val leftChar = s[left].code
                need[leftChar]++
                if (need[leftChar] > 0) missing++
                left++
            }
        }
        return if (bestLen > s.length) "" else s.substring(bestStart, bestStart + bestLen)
    }
}
