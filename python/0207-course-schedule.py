# 207. Course Schedule
# https://leetcode.com/problems/course-schedule/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Build an adjacency list from each prerequisite to the courses that depend on it and
#   count the in-degree of every course. Kahn's BFS: start with all courses of in-degree
#   0, pop one at a time, and decrement its dependents, enqueuing any that reach 0. All
#   courses can be finished exactly when every course gets popped (no cycle).
#
# Complexity: O(V+E) time, O(V+E) space

from collections import deque

class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        graph = [[] for _ in range(numCourses)]
        indegree = [0] * numCourses
        for course, pre in prerequisites:
            graph[pre].append(course)
            indegree[course] += 1

        queue = deque(i for i in range(numCourses) if indegree[i] == 0)
        taken = 0
        while queue:
            cur = queue.popleft()
            taken += 1
            for nxt in graph[cur]:
                indegree[nxt] -= 1
                if indegree[nxt] == 0:
                    queue.append(nxt)
        return taken == numCourses
