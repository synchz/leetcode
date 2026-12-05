// 80. Remove Duplicates from Sorted Array II
// https://leetcode.com/problems/remove-duplicates-from-sorted-array-ii/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Two pointers: k marks the end of the kept prefix.
//   A value is kept if fewer than two items are kept so far, or if it
//   differs from the value two slots back in the kept prefix.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun removeDuplicates(nums: IntArray): Int {
        var k = 0
        for (n in nums) {
            // keep a number if fewer than two copies are already kept
            if (k < 2 || n != nums[k - 2]) {
                nums[k] = n
                k++
            }
        }
        return k
    }
}
