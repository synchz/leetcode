// 202. Happy Number
// https://leetcode.com/problems/happy-number/
// Difficulty: Easy
// List: Top Interview 150
//
// Approach:
//   Repeatedly replace the number with the sum of squares of its digits.
//   Keep a set of values already seen; if we reach 1 the number is happy,
//   and if a value repeats we are in a cycle and it is not.
//
// Complexity: time O(log n) per step with a short cycle, space O(log n)

class Solution {
    fun isHappy(n: Int): Boolean {
        val seen = HashSet<Int>()
        var current = n
        while (current != 1 && seen.add(current)) {
            var sum = 0
            var rest = current
            while (rest > 0) {
                val digit = rest % 10
                sum += digit * digit
                rest /= 10
            }
            current = sum
        }
        return current == 1
    }
}
