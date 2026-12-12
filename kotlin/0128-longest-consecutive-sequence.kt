// 128. Longest Consecutive Sequence
// https://leetcode.com/problems/longest-consecutive-sequence/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Put all numbers in a set. Only start counting from a number whose
//   predecessor is not in the set, then walk upward while the next number exists.
//   Each number is visited a constant number of times.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun longestConsecutive(nums: IntArray): Int {
        val seen = nums.toHashSet()
        var best = 0
        for (num in seen) {
            if (!seen.contains(num - 1)) {
                var current = num
                var length = 1
                while (seen.contains(current + 1)) {
                    current++
                    length++
                }
                if (length > best) best = length
            }
        }
        return best
    }
}
