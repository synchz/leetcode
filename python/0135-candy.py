# 135. Candy
# https://leetcode.com/problems/candy/
# Difficulty: Hard
# List: Top Interview 150
#
# Approach:
#   Two passes. Give everyone one candy, then sweep left to right so a higher
#   rating than the left neighbor gets one more candy than it. Sweep right to
#   left and do the same against the right neighbor, keeping the larger value.
#
# Complexity: time O(n), space O(n)

class Solution:
    def candy(self, ratings: List[int]) -> int:
        n = len(ratings)
        candies = [1] * n
        for i in range(1, n):
            if ratings[i] > ratings[i - 1]:
                candies[i] = candies[i - 1] + 1
        for i in range(n - 2, -1, -1):
            if ratings[i] > ratings[i + 1]:
                candies[i] = max(candies[i], candies[i + 1] + 1)
        return sum(candies)
