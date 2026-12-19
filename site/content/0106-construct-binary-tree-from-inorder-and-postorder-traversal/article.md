---
title: "LeetCode 106: Construct Binary Tree from Inorder and Postorder Traversal"
cover: lc106-cover.png
source: article.md
---

**Medium · Top Interview 150 · Tree · Hash Table · Divide and Conquer**

![LeetCode 106 cover: read postorder backward, split inorder at the root, and build the right subtree before the left.](assets/lc106-cover.png)

The easy part is identifying the root. The part that usually causes bugs is consuming the remaining postorder values in the correct order.

Given the inorder and postorder traversals of the same binary tree, reconstruct the original tree. The implementation below uses a hash map to locate each root in inorder and a single cursor that moves backward through postorder.

The important detail is the order of recursive calls: **right first, then left**. That order is not a stylistic choice. It follows directly from reading postorder backward.

## Problem statement

You receive two integer arrays:

- `inorder`, the tree visited as left subtree, root, right subtree.
- `postorder`, the tree visited as left subtree, right subtree, root.

Return the binary tree represented by those traversals.

Example:

```text
inorder   = [9, 3, 15, 20, 7]
postorder = [9, 15, 7, 20, 3]

Output:
       3
      / \
     9   20
        /  \
       15   7
```

The constraints matter:

- `1 <= inorder.length <= 3000`
- Both arrays have the same length.
- Values are unique.
- Every postorder value also appears in inorder.
- Both arrays are valid traversals of the same tree.

Unique values let us map each node value to exactly one inorder position. We do not need to search the active inorder range at every recursive call.

Problem: [LeetCode 106](https://leetcode.com/problems/construct-binary-tree-from-inorder-and-postorder-traversal/).

## The traversal relationship gives us the algorithm

Inorder has this structure:

```text
left subtree | root | right subtree
```

Postorder has this structure:

```text
left subtree | right subtree | root
```

The final postorder element is therefore the root of the current subtree. Once we find that value in inorder, its position divides the current inorder interval into two independent ranges.

For the example:

```text
inorder   = [9, 3, 15, 20, 7]
                         ^
postorder = [9, 15, 7, 20, 3]
                              ^
```

The root is `3`. Its inorder position gives us:

```text
left inorder  = [9]
root          = 3
right inorder = [15, 20, 7]
```

The postorder values before the root contain both subtrees, but the reverse cursor sees the right subtree first.

That is the reason this implementation constructs the right child before the left child.

## Why a left-first recursive call fails

A tempting implementation reads the final postorder value as the root and then calls `build(left)` before `build(right)`. That call order does not match the direction in which the shared postorder cursor is moving.

For the example, the cursor initially points to `3`. After consuming it, the next value from the end is `20`, the root of the right subtree. If the code tries to build the left subtree first, it consumes `20` as though it belonged to the left interval. The inorder lookup and active interval no longer describe the same subtree.

There are two ways to avoid this mismatch:

1. Keep a forward postorder cursor and calculate the exact postorder subranges for each recursive call.
2. Keep a reverse cursor and construct the right subtree before the left subtree.

The supplied Kotlin and Python implementations use the second option. It avoids passing postorder boundaries through every call.

## Data structures and state

The implementation maintains three pieces of state.

| State | Meaning | Why it is needed |
|---|---|---|
| `index` | Maps a node value to its position in inorder | Finds the root split in average O(1) lookup time |
| `post` | Index of the next postorder value to consume, moving backward | Selects the current subtree root |
| `lo`, `hi` | Inclusive inorder bounds for the current subtree | Defines which values belong to this subtree |

The recursive function `build(lo, hi)` returns the root of the subtree represented by the inorder interval from `lo` through `hi`.

Its invariant is:

> At entry, the unconsumed prefix `postorder[0..post]` ends with the root of the subtree represented by `inorder[lo..hi]`. The cursor points to that root. The function consumes exactly the values belonging to that subtree and returns its reconstructed root.

The base case is `lo > hi`. There are no values in the interval, so the subtree is empty and the function returns `null`.

For a nonempty interval:

1. Read `postorder[post]` and decrement the cursor.
2. Create a node for that value.
3. Look up its inorder position, `mid`.
4. Build the right interval `[mid + 1, hi]`.
5. Build the left interval `[lo, mid - 1]`.
6. Return the node.

The order of steps 4 and 5 is essential.

## Walk through the example

Start with:

```text
inorder   = [9, 3, 15, 20, 7]
postorder = [9, 15, 7, 20, 3]
post      = 4
```

The hash map is:

```text
value -> inorder index
9     -> 0
3     -> 1
15    -> 2
20    -> 3
7     -> 4
```

The recursive construction consumes values in this order:

| Call | Inorder interval | Value consumed | Recursive work |
|---|---|---:|---|
| `build(0, 4)` | `[9, 3, 15, 20, 7]` | 3 | Build right `[15, 20, 7]` |
| `build(2, 4)` | `[15, 20, 7]` | 20 | Build right `[7]` |
| `build(4, 4)` | `[7]` | 7 | Both children are empty |
| `build(2, 2)` | `[15]` | 15 | Both children are empty |
| `build(0, 0)` | `[9]` | 9 | Both children are empty |

The cursor moves from index 4 to 0. The recursive call stack returns in the opposite direction, attaching the completed children to their parent nodes.

![Animated flowchart showing reverse postorder consumption and the right-before-left recursive construction for the example tree.](assets/lc106-operation-flow.gif)

*The cursor selects 3, then 20, 7, 15 and 9. The right subtree is completed before control returns to build the left subtree.*

At the end, the structure is:

```text
       3
      / \
     9   20
        /  \
       15   7
```

The reconstructed tree produces the original traversals:

```text
inorder   = [9, 3, 15, 20, 7]
postorder = [9, 15, 7, 20, 3]
```

## Kotlin implementation

Repository source: [0106-construct-binary-tree-from-inorder-and-postorder-traversal.kt](https://github.com/synchz/leetcode/blob/main/kotlin/0106-construct-binary-tree-from-inorder-and-postorder-traversal.kt).

```kotlin
class Solution {
    private var post = 0
    private lateinit var postorder: IntArray
    private val index = HashMap<Int, Int>()

    fun buildTree(inorder: IntArray, postorder: IntArray): TreeNode? {
        this.postorder = postorder
        post = postorder.size - 1
        index.clear()
        for (i in inorder.indices) index[inorder[i]] = i
        return build(0, inorder.size - 1)
    }

    private fun build(lo: Int, hi: Int): TreeNode? {
        if (lo > hi) return null
        val v = postorder[post--]
        val root = TreeNode(v)
        val mid = index[v]!!
        root.right = build(mid + 1, hi)
        root.left = build(lo, mid - 1)
        return root
    }
}
```

A few lines carry most of the algorithm.

- `post = postorder.size - 1` starts at the final postorder element, which is the root.
- The loop builds the value-to-index map once. This prevents a linear scan of inorder for every node.
- `val v = postorder[post--]` reads the current root and moves the cursor left.
- `val mid = index[v]!!` finds the root's position. The non-null assertion is safe under the problem guarantee that each postorder value appears in inorder.
- `root.right` is assigned before `root.left`, matching the reverse traversal order.
- `lo > hi` handles empty subtrees. A leaf reaches this base case for both children.

The `index` map is cleared at the start of each public call because it is an instance field. The cursor and stored postorder reference are also reset, so reusing the same `Solution` instance does not retain the previous invocation's traversal state.

## Python implementation

Repository source: [0106-construct-binary-tree-from-inorder-and-postorder-traversal.py](https://github.com/synchz/leetcode/blob/main/python/0106-construct-binary-tree-from-inorder-and-postorder-traversal.py).

```python
class Solution:
    def buildTree(self, inorder: List[int], postorder: List[int]) -> Optional[TreeNode]:
        index = {v: i for i, v in enumerate(inorder)}
        post = len(postorder) - 1

        def build(lo, hi):
            nonlocal post
            if lo > hi:
                return None
            v = postorder[post]
            post -= 1
            root = TreeNode(v)
            mid = index[v]
            root.right = build(mid + 1, hi)
            root.left = build(lo, mid - 1)
            return root

        return build(0, len(inorder) - 1)
```

Python keeps the traversal state local to `buildTree`. The nested `build` function uses `nonlocal post` because it reads and updates the cursor defined in the enclosing function.

This also means independent calls do not share mutable traversal state. The dictionary comprehension builds the same value-to-inorder-index lookup as the Kotlin loop.

The two implementations use the same inclusive interval boundaries and the same right-before-left update order. The only meaningful language difference here is how the cursor is scoped.

## Correctness argument

We can prove the recursive function correct by induction on the number of nodes in its inorder interval.

**Base case:** If `lo > hi`, the interval is empty. The represented subtree has no nodes, and returning `null` is correct.

**Inductive step:** Assume the function correctly reconstructs every valid subtree with fewer than `m` nodes. Consider a valid subtree with `m` nodes.

Its final postorder value is its root, so reading `postorder[post]` selects the correct root. The root's unique position `mid` in inorder divides the subtree into exactly two ranges: `[lo, mid - 1]` for the left subtree and `[mid + 1, hi]` for the right subtree.

Because postorder lists the right subtree immediately before the root when read backward, the reverse cursor encounters the right subtree's root and descendants before it encounters the left subtree. Calling `build(mid + 1, hi)` first therefore consumes exactly the right subtree's postorder values. By the induction hypothesis, it reconstructs the right subtree correctly.

The remaining cursor now points at the root of the left subtree. The second call reconstructs that interval correctly by the same induction hypothesis.

Attaching those two returned subtrees to the selected root gives the unique tree represented by the current inorder and postorder intervals. Therefore the function is correct for `m` nodes.

By induction, the initial call reconstructs the entire tree.

## Complexity analysis

Let `n` be the number of nodes.

| Work | Time |
|---|---:|
| Build the inorder index map | O(n) average |
| Consume each postorder value once | O(n) |
| Perform one hash-map lookup per node | O(n) average total |
| Create and attach each tree node once | O(n) |
| Total | **O(n) average** |

The hash map provides average O(1) lookup per value. Under pathological hash collisions, individual lookups can be slower, so the linear time bound is the expected bound for the standard hash-map implementation.

Space usage:

- The inorder index map stores `n` entries: O(n).
- The recursive call stack is O(h), where `h` is the tree height. It is O(log n) for a balanced tree and O(n) for a completely skewed tree.
- The reconstructed tree contains `n` nodes: O(n) output storage.

Therefore, total auxiliary space is **O(n)**, including the map and worst-case recursion stack. The returned tree itself also requires O(n) storage. If output storage is excluded, auxiliary space remains O(n).

## Edge cases worth checking

| Shape or condition | Inorder | Postorder | Expected structure |
|---|---|---|---|
| Single node | `[-1]` | `[-1]` | One node, no children |
| Only left children | `[3, 2, 1]` | `[3, 2, 1]` | Root 1, then left 2, then left 3 |
| Only right children | `[1, 2, 3]` | `[3, 2, 1]` | Root 3, then right 2, then right 1 |
| Root with two children | `[1, 2, 3]` | `[1, 3, 2]` | Root 2, left 1, right 3 |

The skewed cases matter because they exercise the maximum recursion depth. With the problem's maximum of 3000 nodes, a highly skewed tree can create a deep recursive call chain. The provided recursive implementation follows the requested interface and standard solution pattern, but recursion-depth limits are worth considering when adapting the algorithm outside LeetCode.

## Common mistakes

**1. Building the left subtree first**

The cursor moves backward through postorder. The next root belongs to the right subtree, not the left.

**2. Mixing inclusive and exclusive interval boundaries**

The code uses inclusive bounds. The left range ends at `mid - 1`, and the right range starts at `mid + 1`. Using `mid` in either range would include the root twice.

**3. Searching inorder on every recursive call**

A linear scan for each root can make the worst-case time O(n²), especially for a skewed tree. Build the index map once.

**4. Forgetting to decrement the cursor**

Every nonempty recursive call must consume exactly one root. If the cursor is not decremented, recursion repeatedly selects the same value.

**5. Assuming duplicate values are supported**

The map stores one index per value. This relies on the problem's uniqueness constraint. If duplicates were allowed, a value alone would not identify the root's position, and the traversal pair might not uniquely determine a tree.

## When to use this pattern

This approach is useful whenever two traversal orders expose complementary information:

- One traversal identifies the next root.
- Another traversal identifies where that root divides the current subtree.
- A cursor or explicit subarray boundaries keep the two traversals synchronized.

For preorder plus inorder, the cursor moves forward and the left subtree is built first. For postorder plus inorder, the cursor moves backward and the right subtree is built first.

The broader lesson is to derive recursive call order from the direction in which the traversal cursor is consumed. The tree split tells us which values belong to each child. The traversal order tells us which child must be constructed next.

## References

- [LeetCode 106: Construct Binary Tree from Inorder and Postorder Traversal](https://leetcode.com/problems/construct-binary-tree-from-inorder-and-postorder-traversal/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0106-construct-binary-tree-from-inorder-and-postorder-traversal.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0106-construct-binary-tree-from-inorder-and-postorder-traversal.py)

The Kotlin and Python code in this article matches the repository implementations linked above. The walkthrough is derived from the official example and the stated traversal constraints.
