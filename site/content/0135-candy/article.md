---
title: "LeetCode 135: Candy"
cover: cover.png
source: article.md
---

**Hard · Top Interview 150 · Greedy · Arrays**

A child with a higher rating must receive more candy than each lower-rated neighbor. The difficulty is that a child can have a constraint on both sides, and a decision made while scanning one direction cannot see the full requirement from the other direction.

The clean solution is to separate those constraints into two passes, then keep the stronger requirement at each position.

![Cover: LeetCode 135 Candy, two directional passes and the minimum allocation](assets/cover.png)

## Problem statement

There are `n` children standing in a line. The integer array `ratings` gives each child's rating. Assign candies under two rules:

1. Every child receives at least one candy.
2. If a child has a higher rating than an adjacent child, the higher-rated child must receive more candies.

Return the minimum total number of candies.

For example:

```text
Input:  ratings = [1, 0, 2]
Output: 5
Allocation: [2, 1, 2]
```

The important constraint is that the line can contain up to \(5 \times 10^4\) children. Repeatedly repairing earlier allocations can become quadratic. We need a linear-time method. The official statement also permits equal ratings, which do not impose a strict candy ordering. [LeetCode 135](https://leetcode.com/problems/candy/description/)

## The constraint is local, but the decision is two-sided

For each adjacent pair \(i-1\) and \(i\), only one of three relationships is possible:

- If `ratings[i] > ratings[i - 1]`, child `i` needs more candy than the child on the left.
- If `ratings[i] < ratings[i - 1]`, child `i - 1` needs more candy than child `i`.
- If the ratings are equal, this pair creates no candy ordering requirement.

The first two cases point in opposite directions. A left-to-right traversal can enforce every constraint against the left neighbor, but it cannot yet know whether a child must receive more candy than a higher-rated neighbor to its right.

That observation gives us the algorithm: enforce the left-side constraints first, then repair only the constraints that point right-to-left.

## Why a single left-to-right pass is not enough

Start every child with one candy. Then scan from left to right. Whenever the current rating is greater than the previous rating, assign one more candy than the previous child.

For `[1, 0, 2]`, the first pass produces:

| Child | 0 | 1 | 2 |
|---|---:|---:|---:|
| Rating | 1 | 0 | 2 |
| Candies after left pass | 1 | 1 | 2 |

The increasing pair `0 -> 2` is handled. But the first child has rating `1`, which is greater than the second child's rating `0`. It still has only one candy, so the left-to-right result violates that pair.

A second pass must move from right to left. When a child has a higher rating than the child to its right, it needs at least one more candy than that right neighbor.

The second pass turns `[1, 1, 2]` into `[2, 1, 2]`.

## The two-pass greedy algorithm

The `candies` array stores the current minimum allocation known for each child.

### Pass 1: enforce the left neighbor

Initialize every entry to `1`.

For each index `i` from `1` to `n - 1`:

```text
if ratings[i] > ratings[i - 1]:
    candies[i] = candies[i - 1] + 1
```

This pass handles every increasing run. A run such as ratings `[2, 3, 4, 5]` needs at least `[1, 2, 3, 4]` candies. Each child in the run is assigned exactly one more candy than the previous child.

A rating that is equal to or lower than the previous rating does not need an increase from this pass. The initial value of one remains valid with respect to the left neighbor.

### Pass 2: enforce the right neighbor

Now scan from `n - 2` down to `0`:

```text
if ratings[i] > ratings[i + 1]:
    candies[i] = max(candies[i], candies[i + 1] + 1)
```

The right-to-left direction matters. When processing `i`, the allocation for `i + 1` has already been finalized with respect to the suffix to its right.

The `max` is equally important. The first pass may already have assigned more candy because of an increasing run to the left. The second pass must raise the allocation only when the right-neighbor constraint requires it. It must never lower a valid requirement established by the first pass.

### Sum the final allocation

After both passes, every adjacent pair satisfies its required ordering. The sum of `candies` is the minimum total.

## Dry run: ratings `[1, 0, 2]`

The example is small enough to inspect every update, but it contains both directions of constraint.

### Initial state

```text
ratings = [1, 0, 2]
candies = [1, 1, 1]
```

One candy is the lower bound for every child.

### Left-to-right pass

At index `1`, compare rating `0` with rating `1`.

```text
0 > 1 ? no
candies = [1, 1, 1]
```

At index `2`, compare rating `2` with rating `0`.

```text
2 > 0 ? yes
candies[2] = candies[1] + 1 = 2
candies = [1, 1, 2]
```

The first pass has enforced every constraint against the left neighbor. The first child still needs to be checked against the child on its right.

### Right-to-left pass

At index `1`, compare rating `0` with rating `2`.

```text
0 > 2 ? no
candies = [1, 1, 2]
```

At index `0`, compare rating `1` with rating `0`.

```text
1 > 0 ? yes
candies[0] = max(1, candies[1] + 1)
            = max(1, 2)
            = 2

candies = [2, 1, 2]
```

The final allocation satisfies both neighbor constraints:

- Child 0 has a higher rating than child 1 and receives `2 > 1`.
- Child 2 has a higher rating than child 1 and receives `2 > 1`.

The total is \(2 + 1 + 2 = 5\).

![Animated two-pass flow for ratings 1, 0, 2. The animation shows initialization, each directional pass, the update at index zero, and the final allocation of 2, 1, 2.](assets/candy-two-pass-flow.gif)

<details>
<summary>Static fallback for the animation</summary>

![Static final state: ratings 1, 0, 2 and candies 2, 1, 2, total 5](assets/candy-two-pass-flow-static.png)

</details>

## Kotlin solution

The implementation below is the verified repository version.

[View Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0135-candy.kt)

```kotlin
class Solution {
    fun candy(ratings: IntArray): Int {
        val n = ratings.size
        val candies = IntArray(n) { 1 }
        for (i in 1 until n) {
            if (ratings[i] > ratings[i - 1]) {
                candies[i] = candies[i - 1] + 1
            }
        }
        for (i in n - 2 downTo 0) {
            if (ratings[i] > ratings[i + 1]) {
                candies[i] = maxOf(candies[i], candies[i + 1] + 1)
            }
        }
        return candies.sum()
    }
}
```

`IntArray(n) { 1 }` establishes the one-candy lower bound. The first loop uses the already-computed value at `i - 1`, so it can extend an increasing run without revisiting earlier positions.

The second loop uses `downTo` to process the suffix before its predecessor. `maxOf` preserves the allocation from the first pass whenever it is already large enough.

The function returns `candies.sum()`. Under the stated constraints, the maximum required sum is well within the Kotlin `Int` range. A strictly increasing or decreasing sequence of length \(50{,}000\) needs \(n(n+1)/2 = 1{,}250{,}025{,}000\) candies, below \(2^{31}-1\).

## Python solution

The Python implementation follows the same update order and conditions.

[View Python solution](https://github.com/synchz/leetcode/blob/main/python/0135-candy.py)

```python
class Solution:
    def candy(self, ratings: List[int]) -> int:
        n = len(ratings)
        candies = [1] * n
        for i in range(1, n):
            if ratings[i] > ratings[i - 1]:
                candies[i] = candies[i - 1] + 1
        for i in range(n - 2, -1, -1):
            if ratings[i] > ratings[i + 1]:
                candies[i] = max(candies[i], candies[i + 1] + 1)
        return sum(candies)
```

`[1] * n` creates the initial allocation. The reverse range `range(n - 2, -1, -1)` includes index zero, so the leftmost child is not skipped.

Python integers grow as needed, so the sum does not have the fixed-width overflow concern of a 32-bit signed integer. The algorithmic complexity remains the same.

## Why the algorithm is correct

We can prove correctness by showing that the final allocation satisfies every constraint and that no valid allocation can use fewer candies at any position.

### 1. The lower bound is respected

Every entry starts at one. Neither pass decreases an entry. Therefore every child receives at least one candy.

### 2. Every left-neighbor constraint is satisfied

After the first pass, consider any adjacent pair `(i - 1, i)` where `ratings[i] > ratings[i - 1]`.

The first pass assigns:

\[
candies[i] = candies[i-1] + 1
\]

The second pass can only increase `candies[i]` or `candies[i - 1]`. More specifically, when it processes `i - 1`, it may raise the left child to satisfy a constraint against `i`, but it does not reduce `candies[i]`. Thus the strict inequality remains satisfied. For a pair where the left rating is higher, the second pass directly enforces that direction.

### 3. Every right-neighbor constraint is satisfied

During the reverse pass, when `ratings[i] > ratings[i + 1]`, the algorithm ensures:

\[
candies[i] \ge candies[i+1] + 1
\]

The reverse traversal has already processed `i + 1`, and later iterations do not decrease its candy count. The required inequality therefore holds in the final array.

Together, these arguments cover both possible strict rating relationships for every adjacent pair. Equal ratings require no ordering constraint.

### 4. No valid allocation can use fewer candies

Take any valid distribution `valid`.

For each child `i`, the left-to-right pass computes the minimum amount forced by the chain of strictly increasing ratings ending at `i`. Any valid distribution must give child `i` at least that many candies.

The right-to-left pass adds the minimum amount forced by a strictly decreasing chain extending from `i` toward the right. Any valid distribution must also satisfy that requirement.

Therefore every valid distribution must assign at least the maximum of those two directional lower bounds at each index. The algorithm assigns exactly that maximum: it starts with the left-side requirement and raises it only when the right-side requirement is larger.

So no valid distribution can have a smaller value at any position than the algorithm's final allocation. Since the algorithm's allocation is itself valid, its sum is minimal.

## Complexity analysis

Let \(n\) be the number of children.

| Operation | Time |
|---|---:|
| Initialize `candies` | \(O(n)\) |
| Left-to-right pass | \(O(n)\) |
| Right-to-left pass | \(O(n)\) |
| Sum the array | \(O(n)\) |
| **Total** | **\(O(n)\)** |

The two loops each visit at most \(n-1\) positions. The final sum visits all \(n\) entries. There is no nested traversal, sorting, recursion, or repeated backward repair.

**Auxiliary space: \(O(n)\).** The `candies` array stores one allocation per child. The loop variables and running values use \(O(1)\) additional space. The output is a scalar, so there is no separate output collection to count.

## Edge cases worth checking

| Ratings | Candies | Total | Why |
|---|---|---:|---|
| `[5]` | `[1]` | 1 | A single child only needs the baseline. |
| `[1, 1, 1]` | `[1, 1, 1]` | 3 | Equal neighbors impose no strict ordering. |
| `[1, 2, 3]` | `[1, 2, 3]` | 6 | The left pass handles the increasing run. |
| `[3, 2, 1]` | `[3, 2, 1]` | 6 | The right pass handles the decreasing run. |
| `[1, 2, 2]` | `[1, 2, 1]` | 4 | The equal pair does not force the last child above the middle child. |
| `[1, 3, 2, 2]` | `[1, 2, 1, 1]` | 5 | A local peak needs more than both lower neighbors. |
| `[1, 2, 3, 2, 1]` | `[1, 2, 3, 2, 1]` | 9 | Both passes meet at the peak. |

The second official example is `[1, 2, 2]`. It is useful because it catches an incorrect interpretation of the rule: equal ratings do not require different candy counts.

## Common mistakes

**Mistake 1: Only scanning left to right.**  
This misses descending relationships when the higher-rated child is on the left. The second pass exists to enforce those constraints.

**Mistake 2: Replacing the value instead of taking the maximum.**  
The reverse pass must preserve a larger value established by the forward pass. Assigning `candies[i] = candies[i + 1] + 1` unconditionally can lower an allocation that is already required by an increasing sequence on the left.

**Mistake 3: Treating equal ratings as an ordering constraint.**  
The condition is strictly higher rating, not higher-or-equal rating. An equality must not trigger an increment.

**Mistake 4: Starting the reverse loop at the last index and reading `i + 1`.**  
The comparison needs a valid right neighbor. Starting at `n - 2` is deliberate.

**Mistake 5: Using a repeated repair loop without bounding its work.**  
A local correction can propagate across a long decreasing prefix. Repeating such repairs may revisit many positions and become \(O(n^2)\). The two-pass method gives each direction one bounded traversal.

## When this pattern is useful

The broader pattern is useful when an element must satisfy independent constraints from both sides of a linear sequence.

Instead of trying to make one traversal anticipate future information, compute one directional requirement, then compute the other and combine them. The combination operation depends on the problem. Here it is `max` because both passes establish lower bounds on the same allocation.

A useful interview follow-up is to ask whether the candy array can be removed. There are slope-based solutions that count increasing and decreasing runs with constant auxiliary space. They require more careful peak and plateau accounting. The two-pass array solution is easier to reason about, and its \(O(n)\) space is comfortably within the given limit.

## References and implementations

- [LeetCode 135: Candy](https://leetcode.com/problems/candy/description/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0135-candy.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0135-candy.py)

The key interview habit is to separate constraints by direction. Once each pass has a precise responsibility, the update order and the use of `max` follow directly from the minimum-allocation requirement.
