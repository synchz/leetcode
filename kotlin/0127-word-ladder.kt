// 127. Word Ladder
// https://leetcode.com/problems/word-ladder/
// Difficulty: Hard
// List: Top Interview 150
//
// Approach:
//   Put wordList into a hash set and return 0 if endWord is missing.
//   Run BFS from beginWord, starting the length at 1. For each word, change
//   every position to every letter from a to z, and enqueue unseen words that
//   are still in the set, removing them so they are not visited again.
//   The first time endWord is reached, return the current length. If the
//   queue empties first, return 0.
//
// Complexity: O(N * L * 26 * L) time, O(N * L) space, where N is the number of words and L is the word length

class Solution {
    fun ladderLength(beginWord: String, endWord: String, wordList: List<String>): Int {
        val words = wordList.toHashSet()
        if (endWord !in words) return 0
        words.remove(beginWord)
        val queue = ArrayDeque<String>()
        queue.addLast(beginWord)
        var steps = 1
        while (queue.isNotEmpty()) {
            steps++
            repeat(queue.size) {
                val chars = queue.removeFirst().toCharArray()
                for (i in chars.indices) {
                    val original = chars[i]
                    for (c in 'a'..'z') {
                        if (c == original) continue
                        chars[i] = c
                        val candidate = String(chars)
                        if (candidate in words) {
                            if (candidate == endWord) return steps
                            words.remove(candidate)
                            queue.addLast(candidate)
                        }
                    }
                    chars[i] = original
                }
            }
        }
        return 0
    }
}
