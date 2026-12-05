// 122. Best Time to Buy and Sell Stock II
// https://leetcode.com/problems/best-time-to-buy-and-sell-stock-ii/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Unlimited transactions are allowed, so every upward step between
//   consecutive days can be taken as profit. Sum all positive differences.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun maxProfit(prices: IntArray): Int {
        var profit = 0
        for (i in 1 until prices.size) {
            if (prices[i] > prices[i - 1]) {
                profit += prices[i] - prices[i - 1]
            }
        }
        return profit
    }
}
