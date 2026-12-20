---
title: "LeetCode 202: Happy Number, Detecting Cycles in a Digit Transformation"
cover: lc202-cover.png
source: article.md
---

![Cover: LeetCode 202 Happy Number. The sequence 19, 82, 68, 100, 1 shows repeated sums of squared digits and the successful terminal state.](assets/lc202-cover.png)

**Difficulty:** Easy  
**Study list:** Top Interview 150  
**Topics:** Hash Table, Math, Cycle Detection  
**Problem:** [LeetCode 202: Happy Number](https://leetcode.com/problems/happy-number/)

## The problem

Given a positive integer `n`, repeatedly replace it with the sum of the squares of its decimal digits. Return `true` if the sequence reaches `1`. If it enters a cycle that does not contain `1`, return `false`.

For example:

```text
Input:  n = 19
Output: true

19 -> 82 -> 68 -> 100 -> 1
```

The constraint is `1 <= n <= 2^31 - 1`. The key detail is that the process may continue forever unless we detect a repeated state. A loop that only checks whether the current value is `1` has no termination guarantee.

The official statement also includes `n = 2`, which is not happy. Its sequence eventually repeats `4`, so it never reaches `1`.

## Start with the transformation

For a value `x`, define one transformation as:

\[
f(x)=\sum_{d \in \text{decimal digits of }x} d^2
\]

We can compute this without converting the number to a string. The remainder operation extracts the last digit, and integer division removes it:

```text
digit = x % 10
sum += digit * digit
x = x / 10
```

For `x = 82`, the loop reads `2` and then `8`:

```text
sum = 0
sum = 0 + 2² = 4
sum = 4 + 8² = 68
```

The value after the digit loop is the next state in the sequence.

## Why a visited set is enough

The transformation is deterministic: the same input value always produces the same next value. That property makes a repeated value conclusive.

Suppose the sequence reaches a value already processed. From that point onward, every future value is forced to repeat in exactly the same order. The sequence has entered a cycle. Since the loop has already checked for `1`, a repeated value means the cycle does not contain `1`, and the answer is `false`.

A hash set stores each state before transforming it. At the start of an iteration:

- If `current == 1`, the number is happy.
- If inserting `current` fails because it is already present, a cycle has been found.
- Otherwise, transform the digits and continue.

This is the core invariant: **every value in `seen` has already been processed once.** A duplicate therefore proves that the deterministic sequence has returned to an earlier point.

## Walk through the successful example

Start with `current = 19` and an empty set.

| Iteration | Current | Digit calculation | Next value | Seen after insertion |
|---:|---:|---|---:|---|
| 1 | 19 | \(1^2 + 9^2\) | 82 | `{19}` |
| 2 | 82 | \(8^2 + 2^2\) | 68 | `{19, 82}` |
| 3 | 68 | \(6^2 + 8^2\) | 100 | `{19, 82, 68}` |
| 4 | 100 | \(1^2 + 0^2 + 0^2\) | 1 | `{19, 82, 68, 100}` |

After the final digit scan, `current` becomes `1`. The next loop condition fails, and the method returns `true`.

![Animated flowchart: the algorithm inserts each current value into a visited set, calculates its squared-digit sum, and updates the current value from 19 to 82 to 68 to 100 to 1.](assets/lc202-operation-flow.gif)

*The active step and the state panel advance together. The path exits as soon as the transformed value becomes 1.*

If the target renderer cannot play animated GIFs, replace the animation at this exact location with `assets/lc202-flow-trace.png`. The fallback is included in the package but is not displayed alongside the GIF by default.

## Kotlin implementation

The repository implementation uses `HashSet<Int>` and combines the cycle check with insertion:

```kotlin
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
```

`seen.add(current)` returns `true` only when the value was not already in the set. This makes the loop condition compact without changing the order of operations. The current value is inserted before its digits are consumed, so a later return to that value is detected.

The inner loop uses `rest`, rather than modifying `current` directly. That keeps the current state intact until its full digit sum has been calculated. Once the scan finishes, `current = sum` advances the sequence exactly once.

The final return handles both exits. Reaching `1` returns `true`; failing the set insertion means the loop stopped on a repeated non-one value, so it returns `false`.

**Repository source:** [kotlin/0202-happy-number.kt](https://github.com/synchz/leetcode/blob/main/kotlin/0202-happy-number.kt)

## Python implementation

```python
class Solution:
    def isHappy(self, n: int) -> bool:
        seen = set()
        current = n
        while current != 1 and current not in seen:
            seen.add(current)
            total = 0
            while current > 0:
                digit = current % 10
                total += digit * digit
                current //= 10
            current = total
        return current == 1
```

Python checks membership and inserts in two statements. The inner loop consumes `current` directly, then assigns the computed total back to it. That is safe because the old value is no longer needed after all of its digits have been processed.

Use `//` for integer division. A regular `/` would produce a floating-point value and would break the remainder-based digit extraction on the next iteration.

**Repository source:** [python/0202-happy-number.py](https://github.com/synchz/leetcode/blob/main/python/0202-happy-number.py)

## Why the algorithm is correct

Consider the sequence \(x_0, x_1, x_2, \ldots\), where \(x_0=n\) and \(x_{i+1}=f(x_i)\).

There are two possible outcomes relevant to the method:

1. Some state is `1`. The problem defines that number as happy, and the method returns `true`.
2. A state repeats before reaching `1`. Because `f` is deterministic, the next state after each occurrence must be identical. Every later state therefore repeats the same cycle, so the sequence cannot reach `1`. The method returns `false`.

The loop cannot continue forever without triggering one of these outcomes under the problem's positive-integer constraints. For a number with `d` decimal digits, one transformation is at most `81d`, because every digit is at most `9`. With the 32-bit input limit, the first transformed value is at most `810`. Subsequent states stay in a small finite range. Since the set records visited states, a repeated value must eventually occur unless the sequence reaches `1`.

The implementation therefore returns `true` exactly for happy numbers.

## Complexity analysis

Let `d` be the number of decimal digits in the current value, so one digit-sum transformation takes \(O(d)\) time. For the usual interview analysis, the sequence has a short bounded tail after the first transformation, so the overall time is stated as **\(O(\log n)\)**, dominated by processing the input's digits. The visited set uses **\(O(\log n)\)** space under the standard bound used for this solution.

There is a useful constraint-specific refinement. Since LeetCode limits `n` to a signed 32-bit positive integer, the first transformed value is at most `810`. All later values are in a fixed finite range, so both the number of stored states and the number of later transformations are bounded by constants for this problem. Under that fixed-width constraint, the practical bound is constant auxiliary space after the first reduction. The repository's stated \(O(\log n)\) bound is the conventional general interview description.

| Work | Cost |
|---|---|
| Extract digits of a value with `d` digits | \(O(d)\) |
| Hash-set insertion or membership | \(O(1)\) average |
| Standard total time bound | \(O(\log n)\) |
| Standard auxiliary-space bound | \(O(\log n)\) |

The set is auxiliary storage. The method does not allocate a second representation of the number or mutate the input.

## Edge cases worth checking

| Input | Expected | Reason |
|---:|---|---|
| `1` | `true` | Already at the terminal state |
| `7` | `true` | Its sequence reaches `1` |
| `19` | `true` | `19 -> 82 -> 68 -> 100 -> 1` |
| `2` | `false` | Enters the non-happy cycle |
| `10` | `true` | `1² + 0² = 1` |
| `2,147,483,647` | `false` | Its sequence enters the same non-happy cycle that contains `4`. |

For the non-happy example, the cycle is:

```text
2 -> 4 -> 16 -> 37 -> 58 -> 89 -> 145 -> 42 -> 20 -> 4
```

When `4` appears for the second time, `seen.add(4)` in Kotlin returns `false`; Python's `current not in seen` condition also fails. Both implementations exit and return `false`.

A common mistake is to add a fixed iteration limit, such as 100 transformations, and assume that reaching the limit means the number is unhappy. That makes correctness depend on an arbitrary constant. The set checks the actual mathematical condition and does not need a guessed cutoff.

## The Floyd cycle-detection alternative

A hash set is easy to explain and makes the repeated state explicit. There is also a constant-space alternative: treat the digit transformation as a linked sequence and use Floyd's tortoise-and-hare algorithm.

The slow pointer advances once per round, while the fast pointer applies the transformation twice. If the sequence reaches `1`, return `true`. If the pointers meet at a value other than `1`, the sequence contains a cycle and the answer is `false`.

That approach removes the visited set, but it requires careful handling of the terminal value and the meeting condition. For this implementation, the set version is easier to audit because the repeated state is directly visible. Floyd's method is a useful follow-up when an interviewer asks for \(O(1)\) auxiliary space.

## Interview takeaways

The useful pattern here is broader than digit arithmetic. Whenever a process repeatedly maps one state to exactly one next state, ask whether a state can repeat. A visited set detects the first repetition directly; Floyd's algorithm can detect a cycle without storing all visited states.

For this problem, the important implementation detail is to preserve the current value until its digit scan is complete, then advance the sequence once. The set check gives the loop a real termination condition, including for inputs that never reach `1`.

**Next question:** When would you choose Floyd's cycle detection over a visited set, even if the set version is simpler to read?

---

### References

- [Official LeetCode problem statement](https://leetcode.com/problems/happy-number/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0202-happy-number.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0202-happy-number.py)
