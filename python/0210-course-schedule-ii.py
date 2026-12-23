# 210. Course Schedule II
# https://leetcode.com/problems/course-schedule-ii/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Build an adjacency list from each prerequisite to its dependent courses and count
#   each course's in-degree. Run Kahn's BFS starting from all courses with in-degree 0,
#   appending each popped course to the result order and decrementing its neighbors.
#   Return the order if all courses were visited, or an empty array if a cycle exists.
#
# Complexity: O(V+E) time, O(V+E) space

from collections import deque
from typing import List


class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(numCourses)]
        indegree = [0] * numCourses
        for course, prereq in prerequisites:
            adj[prereq].append(course)
            indegree[course] += 1

        queue = deque(i for i in range(numCourses) if indegree[i] == 0)
        order = []

        while queue:
            curr = queue.popleft()
            order.append(curr)
            for nxt in adj[curr]:
                indegree[nxt] -= 1
                if indegree[nxt] == 0:
                    queue.append(nxt)

        return order if len(order) == numCourses else []
