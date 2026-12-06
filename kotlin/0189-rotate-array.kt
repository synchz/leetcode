// 189. Rotate Array
// https://leetcode.com/problems/rotate-array/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Reduce k modulo n, reverse the whole array, then reverse the first k
//   items and the remaining n - k items separately.
//
// Complexity: time O(n), space O(1) for the in-place Kotlin version

class Solution {
    fun rotate(nums: IntArray, k: Int): Unit {
        val n = nums.size
        val shift = k % n
        reverse(nums, 0, n - 1)
        reverse(nums, 0, shift - 1)
        reverse(nums, shift, n - 1)
    }

    private fun reverse(nums: IntArray, from: Int, to: Int) {
        var i = from
        var j = to
        while (i < j) {
            val temp = nums[i]
            nums[i] = nums[j]
            nums[j] = temp
            i++
            j--
        }
    }
}
