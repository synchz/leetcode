---
title: "LeetCode 71: Simplify Path"
cover: cover.png
source: article.md
---

**Difficulty:** Medium  
**Study list:** Top Interview 150  
**Pattern:** Stack / path parsing  
**Implementations:** [Kotlin](https://github.com/synchz/leetcode/blob/main/kotlin/0071-simplify-path.kt) · [Python](https://github.com/synchz/leetcode/blob/main/python/0071-simplify-path.py)  
**Problem:** [LeetCode 71](https://leetcode.com/problems/simplify-path/)

## The decision: keep only the directories that survive navigation

A path can contain repeated separators, references to the current directory, and instructions to move to a parent directory. Replacing these strings independently is awkward because a `..` component depends on the directory immediately before it after all earlier operations have been applied.

A stack matches that behavior. A normal directory name adds one level. A `..` component removes the most recent level when one exists. Empty components and `.` do not change the current location.

For example:

```text
Input:  /home//user/Documents/../Pictures/./
Output: /home/user/Pictures
```

The input is an absolute Unix-style path. The canonical result starts with one slash, uses one slash between directory names, has no trailing slash unless it is `/`, and contains no navigation components.

The important constraint is `1 <= path.length <= 3000`. A single pass over the components is sufficient. The solution does not need filesystem access or to resolve whether any directory exists.

## What each component means

Splitting on `/` turns the path into independent tokens. The tokens fall into three groups:

| Component | Meaning | Stack operation |
|---|---|---|
| `""` | A repeated slash or a leading/trailing separator | Ignore |
| `"."` | Current directory | Ignore |
| `".."` | Parent directory | Pop if the stack is not empty |
| Any other token | A directory name, including `"..."` | Push |

The distinction between `.` and `...` matters. Only the exact tokens `.` and `..` have navigation semantics. A name such as `...` is an ordinary directory name and must remain in the result.

## Why a stack fits

The stack represents the directory sequence from the root to the current location.

Suppose the processed components are `home`, `user`, and `Documents`. The stack is:

```text
bottom                         top
[ home | user | Documents ]
```

Processing `..` removes `Documents`. The previous directory, `user`, becomes the current location. This is precisely last-in, first-out behavior.

The root boundary is represented by an empty stack. If another `..` arrives while the stack is empty, it cannot move above `/`, so the operation is ignored. Checking before popping is what prevents an invalid result.

## Algorithm

1. Split the absolute path on `/`.
2. Create an empty stack of directory names.
3. For each component, in input order:
   - Ignore it if it is empty or exactly `.`.
   - If it is `..`, remove the last stack entry only when the stack is non-empty.
   - Otherwise, append the component to the stack.
4. Join the remaining names with `/` and prepend one leading `/`.

The final construction handles both cases. An empty stack joins to an empty string, so the result is `/`. A non-empty stack becomes a slash-separated path with no trailing slash.

## Dry run

Use this input to exercise all three operations:

```text
/home//user/Documents/../Pictures/./2024/../../Pictures
```

The table omits empty tokens from the display only after recording that they are ignored. The stack is shown from bottom to top.

| Token | Decision | Stack after processing |
|---|---|---|
| `home` | Push | `[home]` |
| `user` | Push | `[home, user]` |
| `Documents` | Push | `[home, user, Documents]` |
| `..` | Pop `Documents` | `[home, user]` |
| `Pictures` | Push | `[home, user, Pictures]` |
| `.` | Ignore | `[home, user, Pictures]` |
| `2024` | Push | `[home, user, Pictures, 2024]` |
| `..` | Pop `2024` | `[home, user, Pictures]` |
| `..` | Pop `Pictures` | `[home, user]` |
| `Pictures` | Push | `[home, user, Pictures]` |

The repeated slash creates an empty component, and that component is ignored. The trailing result is:

```text
/home/user/Pictures
```

The useful question while tracing is: after this token, which directory names are still on the route from root to the current location? That is exactly what the stack stores.

![Animated walkthrough of path components being pushed, popped, or ignored.](assets/simplify-path-flow.gif)

<sub>Static fallback: `assets/simplify-path-flow-fallback.png`.</sub>

## Kotlin implementation

File: [`kotlin/0071-simplify-path.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0071-simplify-path.kt)

```kotlin
class Solution {
    fun simplifyPath(path: String): String {
        val stack = ArrayDeque<String>()
        for (part in path.split("/")) {
            when (part) {
                "", "." -> continue
                ".." -> if (stack.isNotEmpty()) stack.removeLast()
                else -> stack.addLast(part)
            }
        }
        return "/" + stack.joinToString("/")
    }
}
```

`ArrayDeque` provides operations at the end of the collection. `addLast` appends a directory, and `removeLast` removes the most recently added directory. `isNotEmpty()` protects the root boundary.

The `when` branches use exact string matches. This is important because `...` and `....` fall through to the ordinary-name branch. The final `joinToString("/")` preserves the stack order and the explicit leading slash makes the root case work without a separate conditional.

## Python implementation

File: [`python/0071-simplify-path.py`](https://github.com/synchz/leetcode/blob/main/python/0071-simplify-path.py)

```python
class Solution:
    def simplifyPath(self, path: str) -> str:
        stack = []
        for part in path.split("/"):
            if part == "" or part == ".":
                continue
            if part == "..":
                if stack:
                    stack.pop()
            else:
                stack.append(part)
        return "/" + "/".join(stack)
```

Python lists work as stacks here. `append` adds a directory and `pop` removes the last one. The truthiness check `if stack` avoids popping an empty list. `join` reconstructs the surviving components in their original order.

Both implementations use the same decisions and operation order. The Kotlin version makes the deque operations explicit; Python uses the list operations commonly used for stack problems.

## Correctness

The key invariant is:

> After processing any prefix of the split path, the stack contains exactly the directory names on the canonical route from `/` to the location represented by that prefix.

We can establish the invariant by induction over the processed components.

**Initially**, no components have been processed. The current location is the root, and the empty stack correctly represents the route from root to root.

**For an empty component or `.`**, the represented location does not change. Leaving the stack unchanged preserves the invariant.

**For `..`**, the represented location moves to its parent. If the stack is non-empty, removing its last name removes exactly the current directory. If it is empty, the current location is already root, and ignoring the operation keeps the location at root.

**For any other component**, the component names a child directory. Appending it extends the route by exactly one directory, so the stack remains the canonical route.

Every component belongs to one of these cases, so the invariant holds after the final component. Joining the stack with single slashes and adding one leading slash produces the required canonical representation.

The loop processes one component per iteration and therefore terminates after the finite split result has been exhausted.

## Complexity analysis

Let `n` be the number of characters in `path`, and let `k` be the number of components produced by splitting on `/`. Since every component consumes at least one input character or is separated by a slash, `k` is `O(n)`.

| Operation | Cost |
|---|---:|
| Split the path | `O(n)` time and `O(n)` storage |
| Process all components | `O(k)` stack operations, hence `O(n)` time |
| Join the surviving names | `O(n)` time in the worst case |
| Total | `O(n)` time and `O(n)` auxiliary space |

Each component is pushed at most once and popped at most once. The total stack work is therefore linear, not `O(n)` per component. The output string can itself contain `O(n)` characters. The split components and stack also require linear storage; the overall auxiliary-space bound remains `O(n)`.

The bound is worst-case `O(n)`. It does not rely on average-case hash behavior or recursion.

## Edge cases worth checking

| Input | Output | Reason |
|---|---|---|
| `/` | `/` | The stack remains empty. |
| `/../` | `/` | The root cannot be popped. |
| `/home/` | `/home` | The trailing empty component is ignored. |
| `/home//foo/` | `/home/foo` | Empty components collapse repeated slashes. |
| `/a/./b` | `/a/b` | `.` does not change the location. |
| `/a/../../b` | `/b` | The second parent operation at root is ignored. |
| `/.../a/../b` | `/.../b` | `...` is a valid name, not a navigation token. |
| `/a/..` | `/` | Removing the only directory returns to root. |

## Common mistakes

**Treating every dot-prefixed name as navigation.** Only exact `.` and `..` tokens have special meaning. Treating `...` as a parent operation loses a valid directory.

**Popping without checking the root boundary.** A path can contain more parent operations than directory names. An empty stack means the path is already at root; another pop must do nothing.

**Removing slashes with string replacements.** Repeated separators, current-directory tokens, and parent-directory tokens interact. A replacement sequence has to account for changing neighbors and is harder to reason about than processing tokens in order.

**Reversing the stack during output.** The stack already stores directories from root to current location. Joining it in iteration order is correct.

## Trade-offs and follow-up questions

The stack approach uses `O(n)` extra space, but it is simple to audit because each token has one local effect. A streaming parser could avoid allocating the full split list, but the stack still needs space for the surviving directory names. With the given input limit of 3000 characters, that extra parser complexity does not improve the asymptotic bound.

A useful follow-up is to ask what changes for relative paths. This problem guarantees an absolute path and defines root as the boundary. Relative paths need a different policy for leading `..` components because there may be no known root to clamp against. That is a change in the problem semantics, not a small implementation detail.

Another follow-up is whether a component such as `...` should be normalized. Under this problem statement, it must be preserved as an ordinary name. Do not substitute a platform path library unless its semantics are known to match the problem exactly.

## References

- [LeetCode 71: Simplify Path](https://leetcode.com/problems/simplify-path/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0071-simplify-path.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0071-simplify-path.py)

---

**Author:** Prikshit Chaudhary
