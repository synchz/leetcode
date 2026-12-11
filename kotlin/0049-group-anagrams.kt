// 49. Group Anagrams
// https://leetcode.com/problems/group-anagrams/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Words that are anagrams have the same letters, so sorting the letters
//   of each word gives a shared key. Group words in a map by that key
//   and return the groups.
//
// Complexity: time O(n * k log k), space O(n * k)

class Solution {
    fun groupAnagrams(strs: Array<String>): List<List<String>> {
        val groups = HashMap<String, MutableList<String>>()
        for (word in strs) {
            val key = String(word.toCharArray().sortedArray())
            groups.getOrPut(key) { mutableListOf() }.add(word)
        }
        return groups.values.toList()
    }
}
