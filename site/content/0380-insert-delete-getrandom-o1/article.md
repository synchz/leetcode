---
title: Removing an Element in O(1) with a List and a Hash Map | LeetCode 380
cover: lc380-cover.png
source: PAGES-LC-0380-article.md
---

Removing 20 from the middle of `[10, 20, 30, 40]` normally means shifting 30 and 40 to the left. But what if the order of the remaining values does not matter?

We can move 40 into the slot occupied by 20, remove the last slot, and end up with `[10, 40, 30]`. Only one remaining value changes its index. That is the observation behind LeetCode 380, **Insert Delete GetRandom O(1)** (Medium).

## The problem

Design a `RandomizedSet` that stores unique integers and supports these operations:

| Operation | Expected behavior |
|---|---|
| `insert(val)` | Add a new value and return true. If it already exists, return false. |
| `remove(val)` | Delete an existing value and return true. Return false if it is missing. |
| `getRandom()` | Pick one currently stored value, giving every value the same chance of selection. |

The interesting constraint is that every operation must take O(1) average time. Values are signed 32-bit integers, there can be up to 200,000 operation calls, and a random lookup is requested only when the set is nonempty.

For example, insert 10, 20, 30 and 40, then remove 20. The removal returns true. The remaining values are 10, 30 and 40, and the next random lookup must return each with probability 1/3.

[Original problem and constraints on LeetCode](https://leetcode.com/problems/insert-delete-getrandom-o1/)

## Why a set or a list alone falls short

A hash set is the natural starting point. Membership, insertion and deletion are O(1) on average. However, a typical hash set does not provide indexed access. Converting it into a list for every random lookup copies all n elements and uses O(n) time and additional space.

A dynamic array gives us constant-time access to an element at any valid index. That makes uniform random selection straightforward. A list alone still has to search for an existing value before insertion or removal. Removing from the middle in the usual way also shifts the elements that follow it. Both can take O(n) time.

A hash map can solve the search problem by recording the index of each value. The remaining problem is the cost of shifting. We can avoid it because `RandomizedSet` has no requirement to preserve insertion order.

## How the two data structures work together

Use the following representation:

- `vals`: a dense dynamic array containing every live value exactly once. Its valid indices are 0 through `vals.size - 1` in Kotlin, or 0 through `len(vals) - 1` in Python.
- `pos`: a hash map from each value to its current index in `vals`.

After inserting 10, 20, 30 and 40, the representation is:

```text
index  0   1   2   3
vals  10  20  30  40

pos = {10: 0, 20: 1, 30: 2, 40: 3}
```

For insertion, check membership in `pos`. If the value is absent, its new index is the current length of `vals`. Record that index and append the value.

For random lookup, choose a uniform random index from the current array bounds and return the value at that index. No hashing or copying is needed for that operation.

Deletion needs a little more care because moving an element changes its recorded index.

## Walk through a removal

Consider `remove(20)` on the state above. The map tells us that `idx = 1`. The last value in the array is 40, so `last = 40`.

What should `pos[40]` contain once 40 moves into index 1? It must contain 1. Leaving it at 3 would make a later removal of 40 use an index that no longer exists.

Here is the exact update order used by both implementations. The intermediate states are internal to a single removal call.

| Step | `vals` | `pos` |
|---|---|---|
| Before removal | [10, 20, 30, 40] | {10:0, 20:1, 30:2, 40:3} |
| Assign `vals[idx] = last` | [10, 40, 30, 40] | {10:0, 20:1, 30:2, 40:3} |
| Assign `pos[last] = idx` | [10, 40, 30, 40] | {10:0, 20:1, 30:2, 40:1} |
| Pop the last slot | [10, 40, 30] | {10:0, 20:1, 30:2, 40:1} |
| Delete `pos[20]` | [10, 40, 30] | {10:0, 30:2, 40:1} |

![Animated remove flowchart tracing removal of 20, moving 40 into index 1, updating its map entry, popping the tail, deleting 20 from the map, then rejecting removal of missing value 99.](assets/lc380-operation-flow.gif)

*The removal updates one index and removes one tail slot; a missing value exits without changing either structure.*

Now `remove(99)` returns false without changing either structure. A subsequent `getRandom()` can select index 0, 1 or 2. If it selects index 1, it returns 40. Each index corresponds to exactly one stored value, so each of the three values has probability 1/3.

## Kotlin implementation

```kotlin
class RandomizedSet() {

    private val vals = ArrayList<Int>()
    private val pos = HashMap<Int, Int>()

    fun insert(`val`: Int): Boolean {
        if (pos.containsKey(`val`)) return false
        pos[`val`] = vals.size
        vals.add(`val`)
        return true
    }

    fun remove(`val`: Int): Boolean {
        val idx = pos[`val`] ?: return false
        val last = vals[vals.size - 1]
        vals[idx] = last
        pos[last] = idx
        vals.removeAt(vals.size - 1)
        pos.remove(`val`)
        return true
    }

    fun getRandom(): Int {
        return vals[kotlin.random.Random.nextInt(vals.size)]
    }
}
```

The `ArrayList<Int>` is important. It provides constant-time indexing and amortized constant-time appends. A linked list would not give us constant-time indexed selection.

The backticks around `val` are necessary because `val` is a Kotlin keyword. The expression ``pos[`val`] ?: return false`` exits on a missing key, while a valid index of zero is handled normally. The call to `removeAt(vals.size - 1)` removes the final slot without shifting subsequent elements. `Random.nextInt(vals.size)` chooses an index from zero (inclusive) to the current size (exclusive).

[View the Kotlin solution on GitHub](https://github.com/synchz/leetcode/blob/main/kotlin/0380-insert-delete-getrandom-o1.kt)

## Python implementation

```python
import random

class RandomizedSet:

    def __init__(self):
        self.vals = []
        self.pos = {}

    def insert(self, val: int) -> bool:
        if val in self.pos:
            return False
        self.pos[val] = len(self.vals)
        self.vals.append(val)
        return True

    def remove(self, val: int) -> bool:
        if val not in self.pos:
            return False
        idx = self.pos[val]
        last = self.vals[-1]
        self.vals[idx] = last
        self.pos[last] = idx
        self.vals.pop()
        del self.pos[val]
        return True

    def getRandom(self) -> int:
        return random.choice(self.vals)
```

Python's list and dictionary serve the same purposes as Kotlin's `ArrayList` and `HashMap`. The call to `self.vals.pop()` removes the tail; using `pop(idx)` for an interior position would shift elements.

The code deliberately tests `val not in self.pos` rather than testing whether the index is truthy. Index 0 is a valid position. `random.choice(self.vals)` samples directly from the nonempty list without copying it.

[View the Python solution on GitHub](https://github.com/synchz/leetcode/blob/main/python/0380-insert-delete-getrandom-o1.py)

## Why this works

At the boundary of every completed operation, these invariants must hold:

- Each live value appears exactly once in `vals`, and the keys of `pos` are precisely those live values.
- For every valid index `i`, `pos[vals[i]] == i`.

Both hold initially because the structures are empty. A rejected insertion or removal changes nothing, so it preserves both.

When insertion succeeds, the value was absent. Appending it creates exactly one new live slot, and recording the previous length gives it the correct index. Existing indices are unaffected.

During removal, let `idx` be the target index. If the target is not the last value, copying the last value into `idx` and assigning `pos[last] = idx` gives that surviving value its new location. Popping the tail removes the temporary duplicate. Deleting the target's map entry leaves exactly the surviving values in both structures, with all other indices unchanged.

If the target is already last, the assignment simply copies a value onto itself. The map entry is temporarily rewritten to the same index, then the tail and its key are removed. This is why the same update sequence also works when the set contains just one value. It is important that the target's map entry is deleted after the assignment to `pos[last]`; otherwise removing the tail could recreate its map entry.

Finally, random lookup does not change the representation. With n live values in n consecutive slots and a uniform draw among those slots, the probability of returning any particular value is 1/n. The selection is uniform regardless of the array's current order. Every public call performs a finite sequence of collection operations; there is no explicit algorithmic loop over the live values.

## Time and space complexity

Let n be the current number of stored values. For array growth, let m be the number of operations in a sequence.

| Operation | Hash set with list conversion for random selection | List alone | List and hash map |
|---|---|---|---|
| Insert | O(1) average | O(n) search | O(1) average, amortized |
| Remove | O(1) average | O(n) search and possible shifts | O(1) average, amortized |
| Get random | O(n) copy | O(1) expected | O(1) expected |
| Stored data | O(n) | O(n) | O(n) logical entries |

Why does removal stay fast? Finding `idx` uses a hash lookup, followed by a constant number of array and map operations. There is no scan or shift. Random lookup uses an indexed read and a bounded uniform integer draw, which is expected O(1) under the standard random-number model.

Hash operations are O(1) on average, not a universal worst-case guarantee. Pathological collisions can make a hash operation as expensive as O(n) in a general hash table, although the exact bound depends on the implementation, and an individual append, deletion or map update can trigger a resize or rehash. Such a resize can cost O(n) when n entries must be moved. Over m operations, geometric resizing contributes O(m) amortized work; with expected constant-time hashing and sampling, the total expected amortized time is O(m).

The representation stores n array values and n map entries, using O(n) logical storage. Dynamic arrays and hash tables may retain capacity after removals, so actual allocated memory can depend on the peak population. Each operation needs O(1) extra working space apart from any temporary allocation by the backing collections during resizing. The returned Boolean or integer uses O(1) output space.

## Edge cases worth checking

| Scenario | Expected result |
|---|---|
| Insert 10 twice | true, then false; only one 10 remains |
| Remove missing value 99 | false; state is unchanged |
| Remove the element at index 0 | true; the former last element receives index 0 |
| Remove the last element | true; no stale map entry remains |
| Remove the sole element | true; both structures become empty |
| Insert a removed value again | true; it receives its new index |
| Store -2,147,483,648 and 2,147,483,647 | Both are valid; each can be inserted, selected and removed |
| Call getRandom with one value | Always returns that value |

Calling `getRandom()` on an empty set is outside the problem contract. A general-purpose API would need to define what happens in that case.

## When the same design would no longer fit

The common mistake is treating the list and the map as independent structures. After an interior deletion, failing to update `pos[last]` might not break the immediate return value. It breaks a later operation that trusts the stored index.

For this particular interface, the extra map is worth the space because it removes the scan without forcing us to sacrifice uniform random selection. If iteration order becomes part of the contract, though, the swap-with-last technique is no longer valid. If duplicates are allowed, one value can correspond to several positions, which requires a different map representation.

There is also no synchronization in either implementation. A production version exposed to concurrent calls would need to protect the list and map together, including during the temporary inconsistent states inside removal.

Code source: [synchz/leetcode](https://github.com/synchz/leetcode), copyright (c) 2026 synchz, [MIT License](https://github.com/synchz/leetcode/blob/main/LICENSE). The full notice accompanies the downloadable source package.
