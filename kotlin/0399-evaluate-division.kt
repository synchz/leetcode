// 399. Evaluate Division
// https://leetcode.com/problems/evaluate-division/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Build a weighted graph where each equation a / b = v adds an edge a -> b with
//   weight v and an edge b -> a with weight 1 / v. For each query, run a BFS from
//   the first variable multiplying edge weights along the path; the product when
//   the second variable is reached is the answer. Return -1.0 if either variable
//   is unknown or no path connects them.
//
// Complexity: O(Q * (V + E)) time, O(V + E) space

class Solution {
    fun calcEquation(equations: List<List<String>>, values: DoubleArray, queries: List<List<String>>): DoubleArray {
        val graph = HashMap<String, MutableList<Pair<String, Double>>>()
        for (i in equations.indices) {
            val a = equations[i][0]
            val b = equations[i][1]
            graph.getOrPut(a) { mutableListOf() }.add(b to values[i])
            graph.getOrPut(b) { mutableListOf() }.add(a to 1.0 / values[i])
        }

        fun bfs(src: String, dst: String): Double {
            if (src !in graph || dst !in graph) return -1.0
            val q = ArrayDeque<Pair<String, Double>>()
            val seen = hashSetOf(src)
            q.addLast(src to 1.0)
            while (q.isNotEmpty()) {
                val (node, prod) = q.removeFirst()
                if (node == dst) return prod
                for ((next, w) in graph[node]!!) {
                    if (seen.add(next)) q.addLast(next to prod * w)
                }
            }
            return -1.0
        }

        return DoubleArray(queries.size) { bfs(queries[it][0], queries[it][1]) }
    }
}
