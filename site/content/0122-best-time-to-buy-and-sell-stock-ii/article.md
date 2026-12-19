---
title: "LeetCode 122: Best Time to Buy and Sell Stock II Using Greedy"
source: PAGES-LC-0122-article.md
---

For a single stock transaction, finding the lowest price before a higher selling price makes sense. LeetCode 122 changes one rule: you can complete as many transactions as you need.

That changes the algorithm. Instead of looking for the best buy and sell pair across the whole array, we can collect profit from every increase between consecutive days. The interesting part is why those local decisions give us the maximum possible profit.

## Understanding the problem

[LeetCode 122](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-ii/) is a Medium array and greedy problem. Given `prices`, where each entry represents the price on one day, return the largest total profit possible from buying and selling. You may make unlimited transactions, but you cannot hold more than one share at a time. You may sell and buy again on the same day. There are no transaction fees or cooldown periods.

Use the official example:

```text
Input:  prices = [7, 1, 5, 3, 6, 4]
Output: 7
```

Buy at 1 and sell at 5 for a profit of 4. Later, buy at 3 and sell at 6 for another 3. The total is 7.

The input contains between 1 and 30,000 prices, each between 0 and 10,000. With that many days, repeatedly searching for possible transactions is unnecessary.

## Start with the transaction decisions

On each day, there are two states: holding a share or not holding one. From either state, you can wait or make the corresponding trade.

A straightforward recursive solution explores both choices at each day, carrying the holding state and the current position. It returns the best profit among valid sequences that finish without an unsold share. Without memoization, a binary decision tree has exponential time in the worst case, O(2^n), and O(n) recursion stack space.

A better general approach is dynamic programming. The maximum future profit depends only on the current day and whether a share is held. Memoizing the two states for each of the n days reduces the time to O(n), with O(n) table and stack space. An iterative version can store just two states and reduce auxiliary space to O(1).

That is a useful baseline, especially for stock problems with extra restrictions. For this version, though, the transaction rules let us simplify further.

## Why adjacent price differences are enough

Consider three prices in an increasing run: `[1, 3, 5]`.

Holding from 1 until 5 earns `5 - 1 = 4`. Selling at 3 and immediately buying again at 3 earns the same total:

```text
(3 - 1) + (5 - 3) = 2 + 2 = 4
```

The intermediate price cancels out. Splitting one profitable transaction into adjacent profitable intervals does not change its profit.

If the next price falls, holding the share through that drop reduces profit. Since we can sell before the drop and buy again afterward without fees, there is no benefit to including a negative difference.

So for every index `i` starting at 1:

- If `prices[i] > prices[i - 1]`, add their difference to `profit`.
- Otherwise, leave `profit` unchanged.

The only state we need to maintain is the running `profit`. The input array already contains the two prices we need for each comparison. No stack, auxiliary array, sorting or stored transaction list is necessary.

## Walkthrough: [7, 1, 5, 3, 6, 4]

Start with `profit = 0` and compare the second price with the first.

![Animated flowchart comparing adjacent prices, adding positive differences, and returning profit 7.](assets/lc122-operation-flow.gif)

Each iteration compares an adjacent pair in the original array:

| i (index) | Previous | Current | Difference | Decision | profit |
| --- | ---: | ---: | ---: | --- | ---: |
| 1 | 7 | 1 | -6 | Skip | 0 |
| 2 | 1 | 5 | +4 | Add 4 | 4 |
| 3 | 5 | 3 | -2 | Skip | 4 |
| 4 | 3 | 6 | +3 | Add 3 | 7 |
| 5 | 6 | 4 | -2 | Skip | 7 |

Pause at index 3. The running profit is already 4, and the price falls from 5 to 3. What should happen to `profit` before we examine the next pair?

It stays at 4. We can close the first transaction at 5, avoid the loss, and then begin the next profitable interval at 3.

The loop finishes after index 5 and returns 7. It never needs to know in advance where the next peak will be.

## Kotlin implementation

```kotlin
class Solution {
    fun maxProfit(prices: IntArray): Int {
        var profit = 0
        for (i in 1 until prices.size) {
            if (prices[i] > prices[i - 1]) {
                profit += prices[i] - prices[i - 1]
            }
        }
        return profit
    }
}
```

[Kotlin solution on GitHub](https://github.com/synchz/leetcode/blob/main/kotlin/0122-best-time-to-buy-and-sell-stock-ii.kt)

The loop begins at 1 because index 0 has no previous day. Kotlin's `until` excludes the upper endpoint, so `prices.size` is never accessed. If the array has only one entry, the loop does not execute.

An `Int` is sufficient: even the loose bound of 29,999 increments of at most 10,000 gives 299,990,000, below the maximum signed 32-bit integer.

## Python implementation

```python
from typing import List

class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        profit = 0
        for i in range(1, len(prices)):
            if prices[i] > prices[i - 1]:
                profit += prices[i] - prices[i - 1]
        return profit
```

[Python solution on GitHub](https://github.com/synchz/leetcode/blob/main/python/0122-best-time-to-buy-and-sell-stock-ii.py)

Python's `range(1, len(prices))` also excludes the upper endpoint. The explicit `List` import makes the snippet runnable outside the judge. Both implementations use direct indexing rather than copying or slicing the prices.

The update order matters: check the current price against the previous price before adding their difference. A decreasing or equal pair contributes nothing.

## Proof of correctness

Let `d[i] = prices[i] - prices[i - 1]` for every index `i` from 1 to `n - 1`.

For any valid transaction that buys at index `a` and sells at index `b`, its profit is the sum of adjacent price differences from `a + 1` through `b`. This is a telescoping sum:

```text
prices[b] - prices[a] = d[a + 1] + ... + d[b]
```

Because we can hold at most one share, valid transactions cannot earn the same adjacent interval twice. Each interval can contribute its difference at most once. Including a negative difference can only reduce the sum. Therefore, no trading sequence can exceed the sum of all positive differences.

That upper bound is attainable. For every strictly positive difference, buy at the previous day's price and sell at the current day's price. Adjacent profitable intervals can be combined into one holding period or separated by a sale and repurchase on the same day. Both are allowed and produce the same profit.

The algorithm collects exactly these positive differences, so it reaches the upper bound and is optimal.

We can also verify the loop invariant: after processing index `i`, `profit` equals the sum of positive differences across the first `i` adjacent intervals. It starts at zero, preserves the invariant whether a difference is added or skipped, and terminates after all `n - 1` intervals have been examined.

## Time and space complexity

Let `n = prices.size` in Kotlin or `len(prices)` in Python.

| Approach | Worst-case time | Auxiliary space |
| --- | --- | --- |
| Recursive decision search | O(2^n) | O(n) stack |
| Memoized dynamic programming | O(n) | O(n) table and stack |
| Iterative two-state dynamic programming | O(n) | O(1) |
| Greedy adjacent differences | O(n) | O(1) |

The greedy solution makes exactly `n - 1` adjacent comparisons and at most `n - 1` additions. Each operation is constant time under the stated bounds. There are no hash operations, allocations proportional to n, recursive calls or input copies.

It returns one integer, so output storage is also O(1). The input itself occupies O(n) space and is not counted as auxiliary storage.

## Edge cases and common mistakes

| Input | Expected profit | Reason |
| --- | ---: | --- |
| `[5]` | 0 | No adjacent pair exists |
| `[7, 6, 4, 3, 1]` | 0 | Every difference is negative |
| `[1, 2, 3, 4, 5]` | 4 | All four increases contribute |
| `[3, 3, 3]` | 0 | Equal prices produce no profit |
| `[1, 4, 1, 4]` | 6 | Two profitable intervals |
| `[0, 10000, 0, 10000]` | 20000 | Both maximum-price increases count |

A common mistake is tracking only the lowest price and the largest possible single-transaction profit. On `[7, 1, 5, 3, 6, 4]`, that would return 5 from buying at 1 and selling at 6. It misses the better result of 7.

Another mistake is summing every difference, including negative ones. That collapses to the last price minus the first and ignores the option to stay out while prices fall.

## When this greedy rule stops working

Deriving the positive-difference rule before writing the code is useful because it makes the restriction behind the optimization explicit.

If there is a transaction fee, buying and selling on every increase could cost more than holding across several days. A cooldown or a maximum number of transactions also prevents us from independently collecting every profitable interval. In those versions, keep the appropriate dynamic programming states instead.

For LeetCode 122, the unrestricted transaction model is what makes a one-pass greedy solution sufficient.

## References

- [Official LeetCode problem and examples](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-ii/)
- [Original Kotlin implementation](https://github.com/synchz/leetcode/blob/main/kotlin/0122-best-time-to-buy-and-sell-stock-ii.kt)
- [Original Python implementation](https://github.com/synchz/leetcode/blob/main/python/0122-best-time-to-buy-and-sell-stock-ii.py)
