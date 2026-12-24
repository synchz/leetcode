// 433. Minimum Genetic Mutation
// https://leetcode.com/problems/minimum-genetic-mutation/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Put the valid mutations from bank into a hash set and run BFS from
//   startGene. At each step, try changing every position to each of A, C, G, T,
//   and enqueue unseen valid genes with step count incremented by one. The first
//   time endGene is dequeued gives the minimum mutations, or -1 if unreachable.
//
// Complexity: O(B * L) time, O(B * L) space where B is bank size and L is gene length (8)

class Solution {
    fun minMutation(startGene: String, endGene: String, bank: Array<String>): Int {
        if (startGene == endGene) return 0
        val valid = bank.toHashSet()
        if (endGene !in valid) return -1

        val genes = charArrayOf('A', 'C', 'G', 'T')
        val queue = ArrayDeque<Pair<String, Int>>()
        val visited = HashSet<String>()
        queue.addLast(startGene to 0)
        visited.add(startGene)

        while (queue.isNotEmpty()) {
            val (curr, steps) = queue.removeFirst()
            if (curr == endGene) return steps

            val chars = curr.toCharArray()
            for (i in chars.indices) {
                val orig = chars[i]
                for (g in genes) {
                    if (g == orig) continue
                    chars[i] = g
                    val next = String(chars)
                    if (next in valid && visited.add(next)) {
                        queue.addLast(next to (steps + 1))
                    }
                }
                chars[i] = orig
            }
        }
        return -1
    }
}
