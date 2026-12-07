// 167. Two Sum II - Input Array Is Sorted
// https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Start one pointer at each end of the sorted array. If the pair sums to
//   less than the target move the left pointer up, if more move the right
//   pointer down, until the pair matches.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun twoSum(numbers: IntArray, target: Int): IntArray {
        var left = 0
        var right = numbers.size - 1
        while (left < right) {
            val sum = numbers[left] + numbers[right]
            if (sum == target) return intArrayOf(left + 1, right + 1)
            if (sum < target) left++ else right--
        }
        return intArrayOf()
    }
}
