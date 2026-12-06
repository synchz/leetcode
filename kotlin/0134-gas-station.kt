// 134. Gas Station
// https://leetcode.com/problems/gas-station/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   If total gas is less than total cost there is no answer. Otherwise scan
//   once with a running tank; whenever it goes negative, no station up to i
//   can be the start, so restart from i + 1 with an empty tank.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun canCompleteCircuit(gas: IntArray, cost: IntArray): Int {
        if (gas.sum() < cost.sum()) return -1
        var start = 0
        var tank = 0
        for (i in gas.indices) {
            tank += gas[i] - cost[i]
            if (tank < 0) {
                start = i + 1
                tank = 0
            }
        }
        return start
    }
}
