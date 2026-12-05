// 238. Product of Array Except Self
// https://leetcode.com/problems/product-of-array-except-self/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   First pass stores the prefix product of everything left of i in result.
//   Second pass walks right to left with a running suffix product and
//   multiplies it in, so no division is needed.
//
// Complexity: time O(n), space O(1) extra besides the output array

class Solution {
    fun productExceptSelf(nums: IntArray): IntArray {
        val n = nums.size
        val result = IntArray(n)
        result[0] = 1
        for (i in 1 until n) {
            result[i] = result[i - 1] * nums[i - 1]
        }
        var suffix = 1
        for (i in n - 1 downTo 0) {
            result[i] = result[i] * suffix
            suffix *= nums[i]
        }
        return result
    }
}
