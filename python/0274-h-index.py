# 274. H-Index
# https://leetcode.com/problems/h-index/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Sort citations in descending order. The paper at position i (0-based)
#   supports h = i + 1 while its count is at least i + 1; stop at the first miss.
#
# Complexity: time O(n log n), space O(n) for the sort

class Solution:
    def hIndex(self, citations):
        citations.sort(reverse=True)
        h = 0
        for i, c in enumerate(citations):
            if c >= i + 1:
                h = i + 1
            else:
                break
        return h
