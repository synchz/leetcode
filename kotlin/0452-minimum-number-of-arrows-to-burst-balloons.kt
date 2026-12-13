// 452. Minimum Number of Arrows to Burst Balloons
// https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Sort the balloons by end position. Shoot at the end of the first balloon and
//   only shoot again when the next balloon starts after the last arrow.
//
// Complexity: time O(n log n), space O(1) extra

class Solution {
    fun findMinArrowShots(points: Array<IntArray>): Int {
        points.sortWith { a, b -> a[1].compareTo(b[1]) }
        var arrows = 1
        var last = points[0][1]
        for (i in 1 until points.size) {
            if (points[i][0] > last) {
                arrows++
                last = points[i][1]
            }
        }
        return arrows
    }
}
