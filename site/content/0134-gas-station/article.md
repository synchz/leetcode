---
title: "Gas Station (LeetCode 134): Why a Failed Route Eliminates Several Starting Points"
cover: lc134-cover.png
source: PAGES-LC-0134-article.md
---

*Greedy algorithms | Medium | Kotlin and Python*

A car runs out of fuel before reaching the next station. If the car started at index 0 and failed at index 1, should we try index 1 next?

That is the decision that makes Gas Station a linear-time problem. Once a candidate fails, the fuel balance tells us which other candidates can be eliminated without simulating another trip.

## What a valid trip looks like

LeetCode 134 gives us two arrays describing a circular route. At station `i`, the car can collect `gas[i]` units of fuel and must spend `cost[i]` units to reach the next station. The tank starts empty, has no capacity limit, and the car always travels clockwise.

Return the zero-based index from which the car can visit every station and return to its starting point without running out of fuel. Return `-1` if no such index exists. The problem guarantees uniqueness when a valid start exists.

The arrays have equal length `n`, with `1 ≤ n ≤ 100,000` and each gas or cost value between 0 and 10,000.

Consider this worked example:

```text
gas  = [3, 1, 4, 2]
cost = [1, 5, 1, 3]
answer = 2
```

Station 0 has more fuel than its outgoing leg requires, but starting there still fails at station 1. Station 2 is the only starting point that completes the entire circuit. A surplus at a single station is therefore insufficient to make it a valid start.

## From repeated simulation to a greedy scan

A straightforward algorithm tries every index as a potential start. For each candidate, begin with an empty tank and examine at most `n` stations in circular order, using `(start + step) % n` to wrap around. At every station add its gas, subtract the outgoing cost, and abandon the candidate if the resulting tank is negative.

The same stretch may be examined from many different starting points. An array with a long run of zero balances followed by a deficit forces repeated traversal of that run. This gives O(n²) worst-case time with O(1) extra space.

Instead of running another simulation after each failure, consider what a failed segment already tells us.

Define the net fuel at station `i` as:

```text
delta = gas[i] - cost[i]
```

The net balance for the entire circuit is independent of the starting station. If the sum of all gas values is smaller than the sum of all cost values, no starting point can work. This is a useful preliminary check, but a nonnegative total does not make every station feasible.

Now scan the stations in index order. Keep two variables after the total-fuel check:

- `start` is the candidate that has not yet been ruled out.
- `tank` is the accumulated net fuel since that candidate.

For every station, add its net fuel to `tank`. If `tank < 0`, the current candidate cannot reach the next station. Set `start = i + 1` and reset `tank` to zero. Retain the previous candidate when the balance is exactly zero: the car can still reach the next station.

We never need to allocate an array of net fuel values; each value is calculated as needed.

## Dry run: one failure eliminates two stations

For the example above, both total gas and total cost equal 10. There is enough fuel overall. Begin with `start = 0` and `tank = 0`.

| Station i | gas[i] | cost[i] | Net fuel | tank before reset | start after step | tank after step |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3 | 1 | +2 | 2 | 0 | 2 |
| 1 | 1 | 5 | -4 | -2 | 2 | 0 |
| 2 | 4 | 1 | +3 | 3 | 2 | 3 |
| 3 | 2 | 3 | -1 | 2 | 2 | 2 |

At station 1, the car starting at station 0 had two units of fuel in reserve and still could not pay for the next leg. Before advancing, consider whether station 1 could be a better starting point. It would start with an empty tank instead of those two units, so it would fail as well.

That lets us skip both stations and continue directly from index 2.

![Animated greedy flowchart. Total gas and cost are both 10. At station 1, tank becomes -2 and start changes from 0 to 2. The remaining scan ends with start 2 and tank 2.](assets/lc134-operation-flow.gif)

*The negative balance eliminates the current candidate and every station examined since it. The total-fuel check remains valid across resets.*

The scan reaches the end of the arrays and returns 2. It does not need a second loop to simulate the wraparound. For clarity, here is what the actual circular trip from station 2 looks like. The tank values are measured after taking the gas at the current station and paying for the outgoing leg.

| Departing station | Next station | Tank after paying |
|---:|---:|---:|
| 2 | 3 | 3 |
| 3 | 0 | 2 |
| 0 | 1 | 4 |
| 1 | 2 | 0 |

The final tank is zero and the car is back at station 2. Notice that the greedy scan ended with `tank = 2`, because it only measured the suffix from station 2 to station 3. The actual circuit ends with zero after the wraparound.

## Kotlin implementation

The implementation in the solution repository first checks the two array sums and exits immediately if the circuit is impossible. Only then does it scan for the candidate.

```kotlin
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
```

`gas.indices` iterates over the valid indices without having to construct a separate array. Kotlin uses `IntArray` to avoid boxed integers. The maximum sum for either input is 100,000 × 10,000 = 1,000,000,000, so the sums and running net balances fit in a signed 32-bit `Int` under the stated constraints.

The negative check must be made after adding the station's net fuel and before advancing the index. Reset the candidate and tank together.

## Python implementation

```python
class Solution:
    def canCompleteCircuit(self, gas: list[int], cost: list[int]) -> int:
        if sum(gas) < sum(cost):
            return -1
        start = 0
        tank = 0
        for i in range(len(gas)):
            tank += gas[i] - cost[i]
            if tank < 0:
                start = i + 1
                tank = 0
        return start
```

The Python version performs the same checks in the same order. Built-in `sum` traverses each list; it does not build another list. Python integers also avoid fixed-width overflow. The `list[int]` type annotations require Python 3.9 or later as written.

Neither implementation modifies the input arrays.

## Why resetting the candidate is safe

Suppose we have reached station `i` from candidate `s` and the accumulated net fuel becomes negative for the first time.

Before that failure, every partial balance from `s` was nonnegative. For any station `k` in the segment `s..i`, the balance accumulated before reaching `k` from `s` was therefore at least zero.

If the car instead started at `k` with no fuel, its balance after attempting to leave station `i` would be:

```text
balance(k to i) = balance(s to i) - balance(s to k-1)
```

The first term is negative; the second is nonnegative (zero when `k = s`). The difference is negative. Either that car has already run out of fuel or it will fail at station `i`. Thus every candidate from `s` through `i` can be eliminated. Moving to `i + 1` cannot skip a valid start.

There is also a way to prove that the final candidate handles the wraparound. Define the conceptual prefix sum `P[j]` as the total net fuel from stations 0 through `j - 1`, with `P[0] = 0`.

During the scan, the running balance is `P[i + 1] - P[start]`. A reset occurs exactly when `P[i + 1] < P[start]`. In other words, `start` tracks an index where the smallest prefix sum seen so far occurs. The code maintains this relation using two integers rather than storing all prefix sums.

At the end, `P[start]` is a global minimum. Every suffix balance from `start` is nonnegative. After crossing from station `n - 1` back to station 0, the balance upon reaching any prefix position `j` is:

```text
P[n] - P[start] + P[j]
= P[n] + (P[j] - P[start])
```

Both terms on the second line are nonnegative: `P[n] ≥ 0` by the feasibility check, and `P[j] ≥ P[start]` by the minimum-prefix property. Consequently the wraparound cannot create a deficit.

The loop terminates after examining each station once. When the preliminary check passes, the final candidate is also a valid array index: since `P[n] ≥ P[0] = 0`, the final iteration cannot introduce a strictly smaller prefix minimum at position `n`.

## Time and space complexity

Let `n` be the number of stations.

| Approach | Worst-case time | Auxiliary space |
|---|---|---|
| Simulate from each candidate | O(n²) | O(1) |
| Total check and greedy scan | O(n) | O(1) |

The greedy implementation performs two linear summation passes, followed by at most one linear scan. If the preliminary check fails, the last scan is skipped. Even though there are up to three passes, their combined work is still O(n).

The loop holds the candidate, running balance and index, with no additional storage proportional to the input. The output is a single integer, so output storage is O(1) too. These are worst-case bounds under the given integer constraints, not average or amortized claims.

## Edge cases that matter

| gas | cost | Expected | Reason |
|---|---|---:|---|
| [1, 2, 3, 4, 5] | [3, 4, 5, 1, 2] | 3 | Official example; a valid route wraps around |
| [2, 3, 4] | [3, 4, 3] | -1 | Official example; total fuel is insufficient |
| [0] | [0] | 0 | A zero balance is sufficient |
| [4] | [5] | -1 | Even a single leg is impossible |
| [1, 0, 2] | [1, 1, 1] | 2 | The first zero balance survives until the later deficit |
| [0, 3] | [1, 1] | 1 | Starting at the final station is valid |
| [3, 0] | [1, 2] | 0 | Starting at index 0 works even with a later deficit |

A common mistake is resetting on `tank <= 0`. An empty tank after paying for a leg is allowed. On `gas = [0]`, `cost = [0]`, such a reset would move the candidate to index 1, which does not exist.

Another mistake is skipping the total-fuel check without maintaining a global total. A locally promising suffix cannot compensate for insufficient fuel across the full circuit.

## An interview follow-up

The initial sums and candidate scan could be combined into one loop by tracking a separate `total` alongside `tank`. This removes the extra input traversals but requires remembering that only the local tank is reset. Both versions have O(n) time and O(1) extra space.

I would keep the separate feasibility check for the first explanation because its purpose is explicit. When the interviewer asks for one physical pass over the arrays, the combined form is a small and useful refinement.

The reasoning depends on an unlimited tank and additive net balances. If the tank has a maximum capacity, reaching a station with more fuel may cause some of the next refill to be discarded. The same additive-balance proof would no longer apply unchanged.

## Problem and source code

- [LeetCode 134. Gas Station](https://leetcode.com/problems/gas-station/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0134-gas-station.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0134-gas-station.py)
- [Repository license](https://github.com/synchz/leetcode/blob/main/LICENSE)

The problem is attributed to LeetCode; the explanation and worked example are written independently. The solution code is from the synchz/leetcode repository, Copyright (c) 2026 synchz, under the MIT License. The complete license accompanies the source files in the downloadable bundle.
