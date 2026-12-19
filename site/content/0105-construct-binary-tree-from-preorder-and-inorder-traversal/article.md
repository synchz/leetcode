---
title: "LeetCode 105: Construct Binary Tree from Preorder and Inorder Traversal"
cover: lc105-cover.png
source: article.md
---

*Medium · Top Interview 150 · Hash Map · Recursion · Divide and Conquer*

![LeetCode 105 cover: preorder chooses the root and inorder identifies the subtree boundary.](assets/lc105-cover.png)

Given preorder and inorder traversals of the same binary tree, reconstruct the original tree. The important constraint is that every node value is unique. That lets us map each value to its position in inorder and avoid searching the array every time we create a node.

The implementation uses one shared preorder cursor and an inclusive inorder interval for each recursive call. Each value is consumed once, and each inorder position is looked up in expected constant time.

- **Problem:** [LeetCode 105, Construct Binary Tree from Preorder and Inorder Traversal](https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/)
- **Kotlin:** [0105-construct-binary-tree-from-preorder-and-inorder-traversal.kt](https://github.com/synchz/leetcode/blob/main/kotlin/0105-construct-binary-tree-from-preorder-and-inorder-traversal.kt)
- **Python:** [0105-construct-binary-tree-from-preorder-and-inorder-traversal.py](https://github.com/synchz/leetcode/blob/main/python/0105-construct-binary-tree-from-preorder-and-inorder-traversal.py)

## The task and the constraint that matters

`preorder` visits a node before its left and right subtrees. `inorder` visits the left subtree, then the node, then the right subtree. Both arrays describe the same tree.

For the first example:

```text
preorder = [3, 9, 20, 15, 7]
inorder  = [9, 3, 15, 20, 7]

Output: [3, 9, 20, null, null, 15, 7]
```

The constraints include:

- `1 <= preorder.length <= 3000`
- Both arrays have the same length.
- Values are unique.
- Every value in one traversal appears in the other.
- Both traversals are guaranteed to come from the same binary tree.

Uniqueness is what makes a single `value -> inorder index` map sufficient. If duplicate values were allowed, a value alone would not identify which occurrence is the root, and this implementation would not be valid without additional disambiguation.

## Why the traversal pair is enough

Preorder starts with the root. For this input, the root is `3`.

Inorder places `3` at index `1`:

```text
inorder:  [9 | 3 | 15, 20, 7]
           left root   right
```

Everything before index `1` belongs to the left subtree. Everything after it belongs to the right subtree.

That gives two independent inorder ranges:

- Left subtree: indices `0..0`, containing `9`.
- Right subtree: indices `2..4`, containing `20, 15, 7`.

Preorder visits the root first, then the entire left subtree, then the entire right subtree. Once `3` is consumed, the next preorder value must therefore be the root of the left range, `9`. After that subtree is complete, the next unconsumed value is `20`, the root of the right range.

The traversal order and the inorder boundary reinforce each other. Neither array needs to be copied or sliced.

## Start with the direct approach

A straightforward recursive solution can take the next preorder value as the root, scan the current inorder range to find it, and recurse on the ranges to its left and right.

The problem is the repeated scan. If a tree is skewed, each call may search almost the entire remaining inorder range. The total work can become:

\[
n + (n-1) + (n-2) + \cdots + 1 = O(n^2)
\]

The unique-value constraint gives us a better option. Build a hash map from each inorder value to its index once. Then every root lookup is expected \(O(1)\), and the recursive calls only divide ranges.

## The recursive state

The helper is:

```text
build(lo, hi)
```

It means: construct the subtree whose nodes occupy the inclusive inorder interval `[lo, hi]`.

It uses two pieces of shared state:

| State | Meaning |
| --- | --- |
| `pre` | Index of the next unconsumed value in preorder |
| `index[value]` | The position of `value` in the inorder traversal |

The helper follows this order:

1. If `lo > hi`, the interval is empty. Return `null`.
2. Read `preorder[pre]`. This is the root of the current subtree.
3. Advance `pre` exactly once.
4. Look up the root value's inorder position, `mid`.
5. Build the left child from `[lo, mid - 1]`.
6. Build the right child from `[mid + 1, hi]`.
7. Return the root.

The order of steps 5 and 6 is important. Preorder lists every node in the left subtree before any node in the right subtree. Building the left subtree first keeps the shared cursor aligned with that sequence.

The ranges are inclusive. Excluding `mid` from both child ranges prevents the root from being included in either subtree.

## Walk through the example

Input:

```text
preorder = [3, 9, 20, 15, 7]
inorder  = [9, 3, 15, 20, 7]
```

The map is:

```text
value:  9  3  15  20  7
index:  0  1   2   3  4
```

The cursor starts at `pre = 0`.

| Call | Value consumed | `mid` | Left range | Right range |
| --- | ---: | ---: | --- | --- |
| `build(0, 4)` | 3 | 1 | `[0, 0]` | `[2, 4]` |
| `build(0, 0)` | 9 | 0 | `[0, -1]` | `[1, 0]` |
| `build(2, 4)` | 20 | 3 | `[2, 2]` | `[4, 4]` |
| `build(2, 2)` | 15 | 2 | `[2, 1]` | `[3, 2]` |
| `build(4, 4)` | 7 | 4 | `[4, 3]` | `[5, 4]` |

Every empty interval returns `null`. The five non-empty intervals create the five nodes.

The final tree is:

```text
        3
       / \
      9   20
          / \
         15  7
```

Its preorder traversal is `3, 9, 20, 15, 7`, and its inorder traversal is `9, 3, 15, 20, 7`, matching both inputs.

![Animated recursion flow for LeetCode 105. Each frame shows the active inorder interval, preorder cursor and partially built tree.](assets/lc105-operation-flow.gif)

*The animation follows the actual recursive call order. Empty intervals return immediately, and the cursor advances only when a non-empty interval creates a node.*

## Kotlin solution

File: `kotlin/0105-construct-binary-tree-from-preorder-and-inorder-traversal.kt`

```kotlin
class Solution {
    private var pre = 0
    private lateinit var preorder: IntArray
    private val index = HashMap<Int, Int>()

    fun buildTree(preorder: IntArray, inorder: IntArray): TreeNode? {
        this.preorder = preorder
        pre = 0
        index.clear()
        for (i in inorder.indices) index[inorder[i]] = i
        return build(0, inorder.size - 1)
    }

    private fun build(lo: Int, hi: Int): TreeNode? {
        if (lo > hi) return null
        val v = preorder[pre++]
        val root = TreeNode(v)
        val mid = index[v]!!
        root.left = build(lo, mid - 1)
        root.right = build(mid + 1, hi)
        return root
    }
}
```

`buildTree` initializes all per-call state before starting recursion. Clearing `index` matters because the map is a property on the `Solution` instance and the same instance can receive another call.

`preorder[pre++]` reads the next root and advances the cursor in the same expression. `index[v]!!` is safe under the problem guarantee that every preorder value exists in inorder. It would be a forced unwrap failure for malformed input, which is outside the stated contract.

The assignments to `root.left` and `root.right` are made only after their recursive calls return. That is the normal postorder behavior of constructing a parent after its children have been built.

## Python solution

File: `python/0105-construct-binary-tree-from-preorder-and-inorder-traversal.py`

```python
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        index = {v: i for i, v in enumerate(inorder)}
        pre = 0

        def build(lo, hi):
            nonlocal pre
            if lo > hi:
                return None
            v = preorder[pre]
            pre += 1
            root = TreeNode(v)
            mid = index[v]
            root.left = build(lo, mid - 1)
            root.right = build(mid + 1, hi)
            return root

        return build(0, len(inorder) - 1)
```

The Python closure keeps `pre` local to one `buildTree` call. Because the nested helper increments it, `nonlocal pre` tells Python to update the variable from the enclosing function rather than create a new local variable.

The cursor increment is on its own line, making the state change explicit. The Kotlin and Python versions perform the same operations in the same order.

## Correctness argument

We can prove the helper returns exactly the subtree represented by its inorder interval.

**Base case.** If `lo > hi`, the interval contains no values. The corresponding subtree is empty, so returning `null` is correct.

**Inductive step.** Assume recursive calls correctly construct every smaller interval. For a non-empty interval, preorder places its root first, so the next unconsumed preorder value is the correct root. The map gives the root's unique position `mid` in inorder. By the definition of inorder traversal, the values in `[lo, mid - 1]` are exactly the left subtree and those in `[mid + 1, hi]` are exactly the right subtree.

The helper recursively constructs those two ranges. The left call runs first, matching preorder's root-left-right order, so the shared cursor consumes exactly the left subtree's preorder values before the right call begins. By the inductive hypothesis, both returned children are correct. Attaching them to the selected root therefore constructs the correct subtree for `[lo, hi]`.

The initial call covers the entire inorder array, so it returns the original tree.

## Complexity analysis

Let `n` be the number of nodes and `h` the height of the reconstructed tree.

| Work or storage | Cost | Reason |
| --- | --- | --- |
| Build the inorder map | `O(n)` expected time | One insertion per value |
| Recursive construction | `O(n)` expected time | One non-empty call and one node creation per value; each map lookup is expected `O(1)` |
| Total time | `O(n)` expected | Map construction plus one visit per node |
| Inorder map | `O(n)` auxiliary space | One entry per distinct value |
| Recursion stack | `O(h)` auxiliary space | One active frame per tree level |
| Output tree | `O(n)` output space | One node per input value |

The auxiliary space is `O(n)` overall because the map takes `O(n)` and the recursion stack can reach `O(n)` for a skewed tree. The output tree is also `O(n)`, but it is the required result rather than temporary workspace.

Hash-map operations are expected constant time, not a deterministic worst-case guarantee. The total time bound is therefore expected `O(n)` under normal hash-table behavior.

## Edge cases worth checking

- **One node:** `preorder = [-1]`, `inorder = [-1]`. The root is created and both child calls return `null`.
- **Only left children:** `preorder = [3, 2, 1]`, `inorder = [1, 2, 3]`. Every root is at the right edge of its active interval, so recursion keeps taking the left branch.
- **Only right children:** `preorder = [1, 2, 3]`, `inorder = [1, 2, 3]`. Every root is at the left edge, so recursion keeps taking the right branch.
- **Balanced shape:** `preorder = [3, 9, 20, 15, 7]`, `inorder = [9, 3, 15, 20, 7]`. Both child ranges are non-empty at the root.
- **Negative values:** The map uses values as keys, so negative integers need no special handling.
- **Repeated calls on one Kotlin `Solution`:** `pre` is reset and `index` is cleared before rebuilding. Omitting either reset would leak state from the previous call.

The problem guarantees valid, matching traversals and unique values. Input validation for mismatched arrays, duplicate values or inconsistent traversal pairs is not part of this implementation.

## A practical trade-off: recursion depth

The algorithm uses `O(h)` call-stack space. A balanced tree has logarithmic height, but a completely skewed tree has height `n`. With the maximum input size of 3000, that distinction matters.

The supplied recursive implementations are retained exactly. Python runtimes with a recursion limit below the tree height can raise `RecursionError` on a sufficiently skewed valid input. Kotlin can also be constrained by the available JVM thread stack. If the target runtime requires a hard guarantee for every maximum-size skewed tree, an iterative construction is a useful follow-up. Do not remove this consideration just because the asymptotic time is linear.

## Common mistakes

1. **Searching inorder on every call.** That repeats work and can make a skewed input quadratic. Build the index map once.
2. **Building the right subtree first.** The next preorder values belong to the left subtree, so the cursor would be consumed in the wrong order.
3. **Including `mid` in a child interval.** The root would be eligible to appear again in a descendant range. Use `mid - 1` and `mid + 1`.
4. **Using half-open and inclusive bounds inconsistently.** This implementation uses inclusive `[lo, hi]` bounds throughout.
5. **Forgetting to reset shared Kotlin state.** A second invocation on the same `Solution` object must start at cursor zero with a fresh index map.

## Interview follow-ups

- How would the implementation change if the traversal arrays contained duplicate values? A single value-to-index map is no longer enough. The input would need a stronger identity rule or a way to select the correct occurrence within the current interval.
- Can the tree be built iteratively? Yes. A stack can track the path of unfinished ancestors while an inorder cursor indicates when a node's left subtree is complete.
- Can the same idea reconstruct a tree from inorder and postorder? Yes. The final postorder element is the root, and the cursor moves backward. The right subtree must be built before the left subtree when consuming postorder backward.

## References

- [LeetCode problem statement and constraints](https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0105-construct-binary-tree-from-preorder-and-inorder-traversal.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0105-construct-binary-tree-from-preorder-and-inorder-traversal.py)

---

*The Kotlin and Python listings above match the repository implementations. The examples and dry run explain the recursive state transitions; no benchmark or additional runtime result is claimed.*
