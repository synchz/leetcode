---
title: "LeetCode 146: Designing an LRU Cache with a Hash Map and a Doubly Linked List"
cover: lru-cover.png
source: article.md
---

![LeetCode 146 LRU Cache cover. A hash map points to nodes in a recency-ordered doubly linked list; the head side is MRU and the tail side is LRU.](assets/lru-cover.png)

**Problem:** [146. LRU Cache](https://leetcode.com/problems/lru-cache/)  
**Difficulty:** Medium  
**Study list:** Top Interview 150  
**Topics:** Hash table, linked list, design

An LRU cache needs to answer two questions quickly: where is a key, and which key was used least recently? A hash map handles the first question. A doubly linked list handles the second.

The important part is making both structures point to the same entries. The map gives direct access to a list node, and the list gives constant-time access to the entry that should be evicted. With that combination, `get` and `put` can both meet the required average O(1) time.

## The task and the constraint that shapes the design

Implement a cache with a fixed positive capacity:

- `get(key)` returns the stored value and marks the entry as recently used. If the key is absent, it returns `-1`.
- `put(key, value)` inserts a new entry or updates an existing one. Either way, that key becomes the most recently used.
- If a new insertion makes the cache larger than its capacity, remove the least recently used entry.

The official constraint allows up to 200,000 calls to `get` and `put`, with capacity between 1 and 3,000. The required average O(1) time for both operations rules out scanning the cache to find a key or to locate the least recently used entry. See the [official statement and constraints](https://leetcode.com/problems/lru-cache/).

For capacity 2, the official example produces:

```text
Operations:
put(1, 1), put(2, 2), get(1), put(3, 3), get(2),
put(4, 4), get(1), get(3), get(4)

Results:
null, null, 1, null, -1, null, -1, 3, 4
```

The cache order below is always written from most recently used (MRU) to least recently used (LRU).

## Why a single structure is not enough

A plain hash map can find a key in average O(1), but it does not tell us which entry was used least recently. Its iteration order is not a substitute for an explicit recency policy.

A list can preserve recency order. However, finding a key in a regular list takes O(n). Moving an element also takes O(n) if the implementation must search for its current position or shift array elements.

The doubly linked list solves the movement problem only when we already have a reference to the node. Each node has `prev` and `next` references, so unlinking it and reconnecting it elsewhere requires a fixed number of pointer updates. The hash map supplies that node reference directly.

The combined representation is:

```text
map[key] ───────────────► node(key, value)

HEAD ⇄ [MRU node] ⇄ ... ⇄ [LRU node] ⇄ TAIL
```

The map stores one entry for every real list node. The dummy head and tail are list sentinels; they are not cache entries and are never stored in the map.

## Data structure responsibilities

### Hash map: key to node

`map[key]` returns the exact node containing that key. It avoids a list traversal. The node stores the key as well as the value. Keeping the key in the node matters during eviction: after unlinking the LRU node, the implementation must also remove its key from the map.

### Doubly linked list: recency order

The list stores real entries between two sentinel nodes:

- `head.next` is the MRU entry.
- `tail.prev` is the LRU entry.
- Every real node has both a predecessor and a successor.
- An empty cache is represented by `head.next == tail` and `tail.prev == head`.

The list direction is a convention. This implementation puts the most recently used entry at the front. A design that puts it at the back can also work, as long as every operation follows the same convention.

### Two pointer helpers

`remove(node)` reconnects the node's predecessor and successor. It assumes the node is a real list node with both neighbors.

`addFront(node)` connects a detached node immediately after `head`. It updates four links: the new node's predecessor and successor, the former first node's predecessor, and `head.next`.

Keeping these operations separate is useful because `get`, update, insertion and eviction all rely on the same pointer manipulation. It also gives us one place to review when debugging a broken list.

## Deriving the operations

### `get(key)`

1. Look up the key in the map.
2. If it is absent, return `-1`. A miss does not change recency.
3. If it exists, detach the node from its current position.
4. Add it immediately after `head`.
5. Return its value.

The move happens even if the node was already first. The helper sequence remains valid in that case: `remove` reconnects its neighbors, and `addFront` puts it back at the front.

### `put(key, value)`

There are two distinct paths.

**The key already exists.** Update the value in the existing node, detach that node, and add it at the front. The map does not need a new entry because the key still points to the same node. The early return prevents the insertion and eviction path from running.

**The key is new.** Create a node, put its reference in the map, and add it at the front. Then check whether the map size exceeds capacity. If it does, the node immediately before `tail` is the LRU entry. Remove it from the list and delete its key from the map.

The supplied implementation inserts first and evicts second. That means the structures temporarily contain `capacity + 1` real entries during the operation. This is safe because the capacity check and eviction happen before `put` returns. The public state after each operation is within the configured capacity.

## The pointer updates that make the list constant-time

For a node `x` between `a` and `b`, removal performs:

```text
a.next = b
b.prev = a
```

The detached node's own links are overwritten when it is inserted elsewhere. There is no need to walk the list or shift any other entry.

To insert `x` between `head` and the current first node `f`:

```text
x.prev = head
x.next = f
f.prev = x
head.next = x
```

The order matters. Save the old first node in `x.next` before changing `head.next`. Then repair the old first node's `prev` link before publishing `x` as the new first node.

The dummy nodes remove special cases. The same `remove` logic works for the first and last real entries because their neighbors are always present. Likewise, `addFront` works when the list is empty because the old first node is then `tail`.

## Walk through the official example

The following trace uses capacity 2. Each list state is MRU first.

| Operation | Result | List after operation | What changed |
|---|---:|---|---|
| `put(1, 1)` | null | `1` | Insert key 1 |
| `put(2, 2)` | null | `2, 1` | Insert key 2 at the front |
| `get(1)` | 1 | `1, 2` | Hit moves key 1 to the front |
| `put(3, 3)` | null | `3, 1` | Insert key 3, then evict key 2 |
| `get(2)` | -1 | `3, 1` | Miss; order is unchanged |
| `put(4, 4)` | null | `4, 3` | Insert key 4, then evict key 1 |
| `get(1)` | -1 | `4, 3` | Miss; order is unchanged |
| `get(3)` | 3 | `3, 4` | Hit moves key 3 to the front |
| `get(4)` | 4 | `4, 3` | Hit moves key 4 to the front |

The key detail is the first eviction. After `get(1)`, key 1 is newer than key 2, so adding key 3 must remove key 2. A cache that only tracks insertion order would get this wrong because the read changed recency.

![Animated LRU cache operation trace. The active operation and decision path are highlighted alongside the map and MRU-to-LRU list state.](assets/lru-operation-flow.gif)

*The animation follows the official capacity-two example. Hits move nodes to the front, misses leave the list unchanged, and new insertions evict the tail predecessor when needed.*

If animation is unavailable in the destination preview, use [the static operation and state trace](assets/lru-flow-trace.png) in the same position. It contains the same decisions and all completed example states.

## Kotlin implementation

The Kotlin implementation uses `HashMap<Int, Node>` and `ArrayDeque` is not needed because the cache requires arbitrary node removal. The custom doubly linked list gives direct control over each link.

```kotlin
// 146. LRU Cache
// https://leetcode.com/problems/lru-cache/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep a hash map from key to node in a doubly linked list with dummy head and
//   tail. The node right after head is the most recently used, the one before tail
//   the least. get and put move the touched node to the front; when put goes over
//   capacity, drop the node before tail and remove its key from the map.
//
// Complexity: time O(1) average per get and put, space O(capacity)

class LRUCache(private val capacity: Int) {
    private class Node(val key: Int, var value: Int) {
        var prev: Node? = null
        var next: Node? = null
    }

    private val map = HashMap<Int, Node>()
    private val head = Node(0, 0)
    private val tail = Node(0, 0)

    init {
        head.next = tail
        tail.prev = head
    }

    private fun remove(node: Node) {
        node.prev!!.next = node.next
        node.next!!.prev = node.prev
    }

    private fun addFront(node: Node) {
        node.prev = head
        node.next = head.next
        head.next!!.prev = node
        head.next = node
    }

    fun get(key: Int): Int {
        val node = map[key] ?: return -1
        remove(node)
        addFront(node)
        return node.value
    }

    fun put(key: Int, value: Int) {
        val existing = map[key]
        if (existing != null) {
            existing.value = value
            remove(existing)
            addFront(existing)
            return
        }
        val node = Node(key, value)
        map[key] = node
        addFront(node)
        if (map.size > capacity) {
            val lru = tail.prev!!
            remove(lru)
            map.remove(lru.key)
        }
    }
}
```

A few details are worth checking:

- `map[key] ?: return -1` exits on a miss before touching the list.
- `remove(node)` followed by `addFront(node)` makes a hit the newest entry.
- Updating an existing node preserves its identity, so the map entry remains valid.
- For a new key, the map is updated before the node is linked into the list. The capacity check then removes the tail predecessor and its map entry.
- `!!` is safe under the list invariant: every real node is linked between two sentinels. If that invariant is broken elsewhere, these assertions will expose the problem rather than silently continue.

## Python implementation

The Python version follows the same structure and operation order. The dictionary maps keys to `Node` objects, while the helper methods own all list rewiring.

```python
# 146. LRU Cache
# https://leetcode.com/problems/lru-cache/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Keep a hash map from key to node in a doubly linked list with dummy head and
#   tail. The node right after head is the most recently used, the one before tail
#   the least. get and put move the touched node to the front; when put goes over
#   capacity, drop the node before tail and remove its key from the map.
#
# Complexity: time O(1) average per get and put, space O(capacity)

class Node:
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None

class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.map = {}
        self.head = Node()
        self.tail = Node()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_front(self, node):
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        node = self.map.get(key)
        if node is None:
            return -1
        self._remove(node)
        self._add_front(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        node = self.map.get(key)
        if node:
            node.value = value
            self._remove(node)
            self._add_front(node)
            return
        node = Node(key, value)
        self.map[key] = node
        self._add_front(node)
        if len(self.map) > self.capacity:
            lru = self.tail.prev
            self._remove(lru)
            del self.map[lru.key]
```

`dict.get` returns `None` for a missing key in this implementation because every stored value is a `Node`, never `None`. The `if node:` branch in `put` is therefore safe. The map is keyed by integers, so a stored node's truth value does not depend on its key or cached value.

## Correctness: the map and list stay in sync

We can reason about the implementation using one invariant:

**After every completed public operation, every cache key appears exactly once in the map and exactly once as a real node in the list; the list is ordered from MRU to LRU; and the map size equals the number of real list nodes.**

Initialization satisfies the invariant. The map is empty, and the two sentinels point to each other.

For a successful `get`, the map finds the unique node. Removing and reinserting that node changes only its position, placing it at the MRU end. The key and value do not change, and the map still points to the same node. The invariant holds. A failed `get` changes nothing, so the invariant also holds.

For an update to an existing key, the value changes in the node already referenced by the map. Moving that node to the front makes it MRU. No entry is added or removed, so the map and list still contain the same keys.

For a new `put`, the new node is added to both structures. At that moment both contain one additional key. If the size is within capacity, the invariant is restored immediately. If the size exceeds capacity, `tail.prev` identifies the LRU node by list order. Removing that node and deleting its key from the map removes the same entry from both structures. The final size is capacity, and the remaining order is correct.

Each operation performs a bounded number of map operations and pointer updates. The implementation therefore meets the required average O(1) time per `get` and `put`.

## Complexity analysis

Let `C` be the configured cache capacity.

| Operation or resource | Complexity | Reason |
|---|---|---|
| `get` | Average O(1) | One hash lookup, two list helper calls, one value read |
| `put` for existing key | Average O(1) | One hash lookup, value update, fixed pointer updates |
| `put` for new key | Average O(1) | One map insertion, fixed pointer updates, optional map deletion |
| Cache storage | O(C) | At most C real nodes and C map entries after an operation |
| Auxiliary work per operation | O(1) | No traversal, sorting or temporary collection |

The hash map's O(1) bound is an average-case bound, not a strict worst-case guarantee. Hash collisions can make an individual lookup or update more expensive. The linked-list work itself is worst-case O(1), because each helper changes a fixed number of references.

The two sentinel nodes add constant storage. The map and real nodes grow with the number of cached entries, which is bounded by `C` after each completed operation. During a new insertion, the supplied code briefly allocates one extra node before eviction, so peak transient storage is still O(C).

## Edge cases worth testing

| Case | Operations | Expected behavior |
|---|---|---|
| Capacity one | `put(7, 70)`, `put(8, 80)`, `get(7)`, `get(8)` | Key 7 is evicted; results `-1`, `80` |
| Update existing key | `put(1, 10)`, `put(1, 99)`, `get(1)` | One entry remains; returns `99` |
| Read changes eviction | `put(1, 1)`, `put(2, 2)`, `get(1)`, `put(3, 3)` | Key 2 is evicted |
| Miss does not change recency | `put(1, 1)`, `put(2, 2)`, `get(9)`, `put(3, 3)` | Key 1 is evicted; key 2 remains |
| Value zero | `put(0, 0)`, `get(0)` | Returns `0`, not `-1` |
| Repeated access | `put(1, 1)`, `get(1)`, `get(1)` | Both reads return 1; key 1 stays MRU |

A common mistake is to update recency only for `get`. The problem treats `put` on an existing key as use too. Another mistake is to remove the LRU node from the list but leave its key in the map. That stale map entry can return a node that is no longer part of the cache.

## Trade-offs and follow-up questions

Python's `OrderedDict` can express an LRU cache with less custom pointer code. It offers `move_to_end` and `popitem(last=False)`, which cover recency updates and oldest-entry removal. That is a useful production option when standard-library clarity matters more than showing the underlying structure. The custom list is useful in an interview because it makes the required data-structure behavior explicit.

In a production cache, this implementation would need additional decisions that the coding problem does not ask for:

- **Concurrency:** a shared cache needs synchronization around the map and list. Protecting only the map is not enough because a single logical operation changes both structures.
- **Expiration:** time-to-live is a separate policy. Expired entries may need lazy removal on access or an expiry structure.
- **Memory pressure:** capacity by entry count assumes entries have similar cost. Real caches may need a weight budget and an eviction policy based on bytes.
- **Metrics:** hit rate, miss rate, eviction count and operation latency help determine whether the cache is useful.
- **Admission policy:** pure LRU can be polluted by one-time scans. Some systems use admission rules or policies such as segmented LRU to reduce that effect.

The core structure remains a good baseline when the requirement is exact LRU behavior with average constant-time access and eviction.

## Source files

The article explains the implementations in the repository. The code links below point to the verified source files:

- [Kotlin: `kotlin/0146-lru-cache.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0146-lru-cache.kt)
- [Python: `python/0146-lru-cache.py`](https://github.com/synchz/leetcode/blob/main/python/0146-lru-cache.py)
- [Official LeetCode problem](https://leetcode.com/problems/lru-cache/)

## Final takeaway

The design works because each data structure has one job. The map answers where a key is. The doubly linked list answers which entry is newest and which one should leave next. Since the map points directly to list nodes, recency updates and eviction do not require a scan.

When reviewing an LRU implementation, check the synchronization invariant first: every real node must have exactly one map entry, and every map entry must point to a node that is still linked into the list.
