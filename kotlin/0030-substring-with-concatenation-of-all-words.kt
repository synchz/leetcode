// 30. Substring with Concatenation of All Words
// https://leetcode.com/problems/substring-with-concatenation-of-all-words/
// Difficulty: Hard
// List: Top Interview 150
//
// Approach:
//   All words have the same length, so for each offset below the word length,
//   slide a window over word-sized chunks and count the words inside it.
//   Shrink from the left when a word repeats too often, reset on a chunk that
//   is not a word, and record the left edge when all words are in the window.
//
// Complexity: time O(n * word length), space O(number of words)

class Solution {
    fun findSubstring(s: String, words: Array<String>): List<Int> {
        val wordLen = words[0].length
        val wordCount = words.size
        val need = HashMap<String, Int>()
        for (w in words) {
            need[w] = (need[w] ?: 0) + 1
        }
        val result = mutableListOf<Int>()
        for (start in 0 until wordLen) {
            var left = start
            val seen = HashMap<String, Int>()
            var count = 0
            var right = start
            while (right + wordLen <= s.length) {
                val word = s.substring(right, right + wordLen)
                if (!need.containsKey(word)) {
                    seen.clear()
                    count = 0
                    left = right + wordLen
                } else {
                    seen[word] = (seen[word] ?: 0) + 1
                    count++
                    while (seen[word]!! > need[word]!!) {
                        val leftWord = s.substring(left, left + wordLen)
                        seen[leftWord] = seen[leftWord]!! - 1
                        count--
                        left += wordLen
                    }
                    if (count == wordCount) {
                        result.add(left)
                    }
                }
                right += wordLen
            }
        }
        return result
    }
}
