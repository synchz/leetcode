// 274. H-Index
// https://leetcode.com/problems/h-index/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Sort citations in descending order. The paper at position i (0-based)
//   supports h = i + 1 while its count is at least i + 1; stop at the first miss.
//
// Complexity: time O(n log n), space O(n) for the sort

class Solution {
    fun hIndex(citations: IntArray): Int {
        val sorted = citations.sortedDescending()
        var h = 0
        for (i in sorted.indices) {
            if (sorted[i] >= i + 1) {
                h = i + 1
            } else {
                break
            }
        }
        return h
    }
}
