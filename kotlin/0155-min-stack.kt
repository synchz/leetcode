// 155. Min Stack
// https://leetcode.com/problems/min-stack/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep a second stack where each entry is the smallest value seen so far at that
//   depth. Push the smaller of the new value and the current minimum, pop both
//   together, and read the minimum from the top of the second stack.
//
// Complexity: time O(1) per operation, space O(n)

class MinStack() {
    private val stack = ArrayDeque<Int>()
    private val mins = ArrayDeque<Int>()

    fun push(`val`: Int) {
        stack.addLast(`val`)
        mins.addLast(if (mins.isEmpty()) `val` else minOf(`val`, mins.last()))
    }

    fun pop() {
        stack.removeLast()
        mins.removeLast()
    }

    fun top(): Int = stack.last()

    fun getMin(): Int = mins.last()
}
