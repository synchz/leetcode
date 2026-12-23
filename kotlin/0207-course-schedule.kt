// 207. Course Schedule
// https://leetcode.com/problems/course-schedule/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Build an adjacency list from each prerequisite to the courses that depend on it and
//   count the in-degree of every course. Kahn's BFS: start with all courses of in-degree
//   0, pop one at a time, and decrement its dependents, enqueuing any that reach 0. All
//   courses can be finished exactly when every course gets popped (no cycle).
//
// Complexity: O(V+E) time, O(V+E) space

class Solution {
    fun canFinish(numCourses: Int, prerequisites: Array<IntArray>): Boolean {
        val graph = Array(numCourses) { mutableListOf<Int>() }
        val indegree = IntArray(numCourses)
        for ((course, pre) in prerequisites) {
            graph[pre].add(course)
            indegree[course]++
        }

        val queue = ArrayDeque<Int>()
        for (i in 0 until numCourses) {
            if (indegree[i] == 0) queue.addLast(i)
        }

        var taken = 0
        while (queue.isNotEmpty()) {
            val cur = queue.removeFirst()
            taken++
            for (next in graph[cur]) {
                indegree[next]--
                if (indegree[next] == 0) queue.addLast(next)
            }
        }
        return taken == numCourses
    }
}
