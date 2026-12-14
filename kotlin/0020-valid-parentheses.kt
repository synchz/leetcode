// 20. Valid Parentheses
// https://leetcode.com/problems/valid-parentheses/
// Difficulty: Easy
// List: Top Interview 150
//
// Approach:
//   Push each opening bracket on a stack. On a closing bracket, the stack must be
//   non-empty and its top must be the matching opener, otherwise the string is
//   invalid. At the end the stack must be empty.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun isValid(s: String): Boolean {
        val stack = ArrayDeque<Char>()
        for (c in s) {
            when (c) {
                '(', '[', '{' -> stack.addLast(c)
                else -> {
                    if (stack.isEmpty()) return false
                    val top = stack.removeLast()
                    if ((c == ')' && top != '(') || (c == ']' && top != '[') || (c == '}' && top != '{')) return false
                }
            }
        }
        return stack.isEmpty()
    }
}
