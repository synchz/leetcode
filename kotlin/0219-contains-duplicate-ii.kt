// 219. Contains Duplicate II
// https://leetcode.com/problems/contains-duplicate-ii/
// Difficulty: Easy
// List: Top Interview 150
//
// Approach:
//   Store the last index where each value was seen in a map.
//   When a value shows up again, check if the gap to its last index is at most k.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun containsNearbyDuplicate(nums: IntArray, k: Int): Boolean {
        val lastIndex = HashMap<Int, Int>()
        for (i in nums.indices) {
            val previous = lastIndex[nums[i]]
            if (previous != null && i - previous <= k) return true
            lastIndex[nums[i]] = i
        }
        return false
    }
}
