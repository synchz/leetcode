// 150. Evaluate Reverse Polish Notation
// https://leetcode.com/problems/evaluate-reverse-polish-notation/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Walk the tokens with a stack of numbers. A number is pushed. An operator pops
//   the right and left operands, applies the operation, and pushes the result.
//   Division truncates toward zero. The last value on the stack is the answer.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun evalRPN(tokens: Array<String>): Int {
        val stack = ArrayDeque<Int>()
        for (t in tokens) {
            when (t) {
                "+", "-", "*", "/" -> {
                    val b = stack.removeLast()
                    val a = stack.removeLast()
                    stack.addLast(
                        when (t) {
                            "+" -> a + b
                            "-" -> a - b
                            "*" -> a * b
                            else -> a / b
                        }
                    )
                }
                else -> stack.addLast(t.toInt())
            }
        }
        return stack.last()
    }
}
