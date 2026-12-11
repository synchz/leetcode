# 49. Group Anagrams
# https://leetcode.com/problems/group-anagrams/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Words that are anagrams have the same letters, so sorting the letters
#   of each word gives a shared key. Group words in a map by that key
#   and return the groups.
#
# Complexity: time O(n * k log k), space O(n * k)

from collections import defaultdict
from typing import List


class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        groups = defaultdict(list)
        for word in strs:
            key = "".join(sorted(word))
            groups[key].append(word)
        return list(groups.values())
