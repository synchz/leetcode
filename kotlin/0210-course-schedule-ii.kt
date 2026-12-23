// 210. Course Schedule II
// https://leetcode.com/problems/course-schedule-ii/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Build an adjacency list from each prerequisite to its dependent courses and count
//   each course's in-degree. Run Kahn's BFS starting from all courses with in-degree 0,
//   appending each popped course to the result order and decrementing its neighbors.
//   Return the order if all courses were visited, or an empty array if a cycle exists.
//
// Complexity: O(V+E) time, O(V+E) space

class Solution {
    fun findOrder(numCourses: Int, prerequisites: Array<IntArray>): IntArray {
        val adj = Array(numCourses) { mutableListOf<Int>() }
        val indegree = IntArray(numCourses)
        for (pair in prerequisites) {
            val course = pair[0]
            val prereq = pair[1]
            adj[prereq].add(course)
            indegree[course]++
        }

        val queue = ArrayDeque<Int>()
        for (i in 0 until numCourses) {
            if (indegree[i] == 0) queue.addLast(i)
        }

        val order = IntArray(numCourses)
        var idx = 0
        while (queue.isNotEmpty()) {
            val curr = queue.removeFirst()
            order[idx++] = curr
            for (nxt in adj[curr]) {
                indegree[nxt]--
                if (indegree[nxt] == 0) queue.addLast(nxt)
            }
        }

        return if (idx == numCourses) order else intArrayOf()
    }
}
