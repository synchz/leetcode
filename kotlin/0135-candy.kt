// 135. Candy
// https://leetcode.com/problems/candy/
// Difficulty: Hard
// List: Top Interview 150
//
// Approach:
//   Two passes. Give everyone one candy, then sweep left to right so a higher
//   rating than the left neighbor gets one more candy than it. Sweep right to
//   left and do the same against the right neighbor, keeping the larger value.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun candy(ratings: IntArray): Int {
        val n = ratings.size
        val candies = IntArray(n) { 1 }
        for (i in 1 until n) {
            if (ratings[i] > ratings[i - 1]) {
                candies[i] = candies[i - 1] + 1
            }
        }
        for (i in n - 2 downTo 0) {
            if (ratings[i] > ratings[i + 1]) {
                candies[i] = maxOf(candies[i], candies[i + 1] + 1)
            }
        }
        return candies.sum()
    }
}
