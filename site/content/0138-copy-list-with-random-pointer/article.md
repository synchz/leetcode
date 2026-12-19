---
title: "LeetCode 138: Copy List with Random Pointer"
cover: 00-cover.png
source: article.md
---

**Medium · Top Interview 150**

![Cover: Copy List with Random Pointer](assets/00-cover.png)

A linked list with a `random` pointer is no longer just a chain. Each node has an ordinary `next` reference and an additional reference that can point to any node in the list or to `null`. A correct deep copy must create new nodes and preserve both relationships without allowing any copied pointer to reach back into the original list.

The supplied Kotlin and Python implementations solve this with a hash map and two passes. The first pass creates all copied nodes. The second pass connects their references. The separation is what makes arbitrary forward, backward, self, and null random pointers straightforward.

## Problem statement and constraints

Given the head of a singly linked list, return a deep copy. Each node contains an integer value, a `next` pointer, and a `random` pointer. `random` may point to any node in the list or be `null`.

The copied list must have the same values and pointer relationships, but every copied node must be a distinct object. The original list must remain unchanged.

A representative input can be described by the node values and random-pointer indices:

```text
values:  [7, 13, 11, 10, 1]
random:  [null, 0, 4, 2, 0]
output:  a separate five-node list with the same next and random relationships
```

The important constraint is that a random pointer can target a node that has not yet been visited by the `next` traversal. It can also point backward or to the same node. The official constraints allow up to 1,000 nodes, values from -10,000 through 10,000, and random references only to nodes in the list or `null`.

Problem: [LeetCode 138, Copy List with Random Pointer](https://leetcode.com/problems/copy-list-with-random-pointer/)

## Why a value-by-value copy is insufficient

A basic linked-list copy can walk from `head` to `null`, allocate a new node for each value, and append it to a new chain. That preserves `next`, but it does not preserve `random`.

Trying to assign `random` immediately during that same pass creates a dependency problem. Suppose node A points randomly to node C, but the traversal has only allocated A and B. The copied version of C does not exist yet, so there is no valid object to assign to `A'`. Copying the integer value is not a substitute: two different nodes can have the same value, and pointer relationships refer to node identity.

The map removes this ordering dependency. It records the correspondence between each original node and its clone, keyed by the original node object itself.

## The two-pass hash map approach

Use a map with this meaning:

```text
original node reference  ->  copied node reference
A                        ->  A'
B                        ->  B'
C                        ->  C'
```

**Pass 1: allocate every copy.** Walk the original `next` chain. For each original node, create a new node with the same value and store it in the map. Do not connect pointers yet. When this pass ends, every node that a `random` pointer can reference already has a clone.

**Pass 2: connect references.** Walk the original chain again. For each original node, find its copy. Set the copy's `next` to the map entry for the original `next`, and set the copy's `random` to the map entry for the original `random`. A null source reference maps to null.

![Two-pass execution flow](assets/02-two-pass-walkthrough.gif)

The map is keyed by node identity, not by `val`. This distinction is essential. Consider two different nodes that both contain `5`. They still need two different copies, and a value-keyed map would collapse them into one entry.

## Walkthrough: resolving forward and backward references

Consider three original nodes in `next` order: A, B, C.

```text
A.next = B       A.random = C
B.next = C       B.random = A
C.next = null    C.random = B
```

After pass 1, the map contains all three pairs:

| Original | Copy | Copy references after pass 1 |
|---|---|---|
| A | A' | `next = null`, `random = null` |
| B | B' | `next = null`, `random = null` |
| C | C' | `next = null`, `random = null` |

At this point, assigning `A'.random = C'` is safe because C' already exists, even though the traversal has not reached C in pass 2. The second pass then fills every copied edge:

| Copy node | `next` becomes | `random` becomes |
|---|---|---|
| A' | B' | C' |
| B' | C' | A' |
| C' | null | B' |

The copied graph now has the same structure as the original. Every edge from the copy points to another copied node or to null. No copied edge points to A, B, or C.

## Kotlin implementation

File: [`kotlin/0138-copy-list-with-random-pointer.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0138-copy-list-with-random-pointer.kt)

```kotlin
class Solution {
    fun copyRandomList(node: Node?): Node? {
        if (node == null) return null
        val map = HashMap<Node, Node>()
        var cur = node
        while (cur != null) {
            map[cur] = Node(cur.`val`)
            cur = cur.next
        }
        cur = node
        while (cur != null) {
            val copy = map[cur]!!
            copy.next = cur.next?.let { map[it] }
            copy.random = cur.random?.let { map[it] }
            cur = cur.next
        }
        return map[node]
    }
}
```

The null check handles an empty list before allocating the map. `HashMap<Node, Node>` stores object-to-object correspondence. In the first loop, `Node(cur.`val`)` creates a distinct node for each original node. The second loop uses safe calls and `let` to look up a mapped target only when the original pointer is non-null.

`map[cur]!!` is safe under the algorithm's invariant: the first pass has already inserted every node reachable through the original `next` chain. The same reasoning applies to `cur.next` and `cur.random`, because the problem guarantees that a non-null random pointer targets a node in this list.

Kotlin's `HashMap` uses `equals` and `hashCode` for key behavior. LeetCode's `Node` objects use reference identity for this purpose. If this algorithm is moved to a custom node type that overrides equality by value, use identity-based keys or ensure equality remains identity-based. Otherwise distinct nodes with equal values could collide logically.

## Python implementation

File: [`python/0138-copy-list-with-random-pointer.py`](https://github.com/synchz/leetcode/blob/main/python/0138-copy-list-with-random-pointer.py)

```python
class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        if not head:
            return None
        copies = {}
        cur = head
        while cur:
            copies[cur] = Node(cur.val)
            cur = cur.next
        cur = head
        while cur:
            copy = copies[cur]
            copy.next = copies.get(cur.next)
            copy.random = copies.get(cur.random)
            cur = cur.next
        return copies[head]
```

Python dictionaries use hashable objects as keys. The provided LeetCode `Node` class is hashable by object identity, so two nodes with equal values remain separate keys. The first pass stores `Node(cur.val)` for every original object. In the second pass, `dict.get` naturally returns `None` when the key is `None`, so both null references are handled without a separate conditional.

The Kotlin and Python versions follow the same update order. They create all copies before assigning any copied pointer. This order is the reason the map lookup for a forward random reference is always available.

## Correctness argument

Let `M` be the map from original nodes to their copies.

After the first pass, the following invariant holds: for every node reachable from the input head by following `next`, `M` contains exactly one newly allocated node with the same value, and that mapped node is distinct from the original. The loop visits each original node once, so the invariant holds when the pass finishes.

During the second pass, assume the invariant holds for the complete map. For the current original node `u`, the algorithm assigns:

- `M[u].next = M[u.next]` when `u.next` is non-null, otherwise null.
- `M[u].random = M[u.random]` when `u.random` is non-null, otherwise null.

Both targets have map entries by the first-pass invariant and the problem's pointer constraints. Therefore each copied edge has the same target relationship as its original edge, but the target is the copied node. The second pass visits every original node, so every copied node receives both references. The returned node `M[head]` is therefore the head of a structurally equivalent list made entirely of new nodes. The original list is never modified.

Both loops advance through `next` and terminate at null because the input structure is a finite singly linked list.

## Complexity analysis

Let `n` be the number of nodes in the list.

| Work | Time | Extra space |
|---|---:|---:|
| First pass, allocate and insert copies | O(n) expected | O(n) map and O(n) copied nodes |
| Second pass, assign two references per node | O(n) expected | O(1) beyond existing structures |
| Total | O(n) expected | O(n) |

Hash map insertion and lookup are expected O(1) per operation, giving expected O(n) time overall. A pathological hash distribution can degrade individual operations, but the standard interview analysis assumes expected constant-time hashing. The map stores one entry per original node, and the output itself contains n nodes. Auxiliary space is O(n), even if the output nodes are reported separately, because the map also holds O(n) references.

## Edge cases and common mistakes

- **Empty list:** return null immediately. No map or node allocation is needed.
- **One node with `random` pointing to itself:** the copy's `random` must point to the copy, not to the original node.
- **All random pointers are null:** the second pass assigns null for each copied random pointer.
- **Random pointers point backward or forward:** both work because all clones exist before wiring begins.
- **Duplicate values:** use original node references as map keys. Values do not uniquely identify nodes.
- **Accidentally reusing an original target:** never assign `copy.random = cur.random` or `copy.next = cur.next`. Those statements would make the copied structure refer into the original list.

One subtle implementation requirement is key semantics. The map must distinguish node objects, not merely their values. This is naturally true for the LeetCode node definitions used by these solutions. A custom class with value-based equality needs an identity-aware mapping strategy.

## Alternative: interweaving copied nodes

There is another common solution that uses O(1) auxiliary space. It inserts each copied node immediately after its original (`A -> A' -> B -> B'`), assigns copied random pointers through `original.random.next`, and then separates the two interleaved lists.

That approach reduces auxiliary map storage, but temporarily mutates the input list and requires careful restoration. It also depends on the interleaving invariant remaining intact while random pointers are assigned. For production code or an interview where clarity and preserving the input are priorities, the hash map version is often the better default. Use interweaving when constant auxiliary space is an explicit requirement and the temporary mutation is acceptable.

## References

- [LeetCode 138: Copy List with Random Pointer](https://leetcode.com/problems/copy-list-with-random-pointer/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0138-copy-list-with-random-pointer.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0138-copy-list-with-random-pointer.py)
