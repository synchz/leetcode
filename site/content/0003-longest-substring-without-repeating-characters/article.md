---
title: "LeetCode 3: Longest Substring Without Repeating Characters"
cover: cover.png
source: article.md
---

**Medium · Top Interview 150 · Sliding Window · Hash Table**

[Problem statement](https://leetcode.com/problems/longest-substring-without-repeating-characters/)

The useful observation in this problem is that a repeated character does not require us to rebuild the current substring. We already know where that character last appeared. If that occurrence is still inside the current window, the left boundary can jump directly past it.

That single index update turns a quadratic scan into a linear pass.

![Cover: Longest Substring Without Repeating Characters](assets/cover.png)

## The problem

Given a string `s`, return the length of its longest contiguous substring that contains no repeated characters.

For example:

```text
Input:  s = "abcabcbb"
Output: 3
```

`abc`, `bca`, and `cab` are all valid longest substrings. The answer is a length, not the substring itself.

The distinction between a substring and a subsequence matters. In `pwwkew`, `wke` is a valid substring of length 3. `pwke` is not contiguous, so it is not a valid answer.

The official constraints allow an empty string and strings up to 100,000 characters. The input can contain English letters, digits, symbols, and spaces. That upper bound makes repeatedly rescanning candidate substrings an expensive strategy.

## Start with the repeated work

A direct approach starts at every index and extends the candidate substring until a duplicate appears. A set can detect duplicates while extending:

```python
best = 0
for start in range(len(s)):
    seen = set()
    for end in range(start, len(s)):
        if s[end] in seen:
            break
        seen.add(s[end])
        best = max(best, end - start + 1)
```

In the worst case, such as a string with no repeated characters, the inner loop visits nearly every remaining character for every starting index. The total work is:

\[
(n) + (n-1) + \cdots + 1 = \frac{n(n+1)}{2} = O(n^2)
\]

The set keeps each individual membership check efficient, but it does not remove the repeated traversal across starting positions.

The repeated work is easy to see in `abcde`. Starting at index 0 discovers `abcde`. Starting at index 1 then scans `bcde` again, and the next start scans `cde`. Those suffixes overlap heavily.

We can keep one window and reuse what the earlier iterations learned.

## The sliding-window model

Maintain a window `[left, right]` whose characters are all unique. `right` advances one position per iteration. A hash map named `last` stores the most recent index at which each character appeared.

For the current character `c = s[right]`, there are two cases:

1. `c` has never appeared, or its last occurrence is before `left`. The current window does not contain `c`, so the window can expand normally.
2. `c` was last seen at an index `prev` where `prev >= left`. That occurrence is inside the current window. Move `left` to `prev + 1`, excluding the old copy.

Then record `last[c] = right` and update the best length with `right - left + 1`.

The condition `prev >= left` is essential. The map remembers the last occurrence in the entire prefix, not only the current window. A character can have a recorded position that the window has already passed. That old occurrence must not move `left` backwards.

### Why jump instead of shrink one position at a time?

Suppose the current window is `abca`, with indices 0 through 3. The new `a` at index 3 repeats the `a` at index 0. To make the window valid, every start at or before index 0 is impossible. The earliest valid new start is index 1.

So `left` becomes `0 + 1`, which is 1. We do not need to inspect or remove `a`, `b`, and `c` one by one. The last-seen map already tells us exactly how far the boundary must move.

## Walk through `abcabcbb`

The window is shown as the inclusive range `[left, right]`. `last` is updated after handling the duplicate.

![Animated sliding-window trace for abcabcbb](assets/sliding-window-trace.gif)

If animation is unavailable, use the static trace below.

![Static sliding-window trace fallback](assets/sliding-window-trace-fallback.png)

| right | char | previous index | left after check | current window | best |
|---:|:---:|---:|---:|:---:|---:|
| 0 | a | none | 0 | a | 1 |
| 1 | b | none | 0 | ab | 2 |
| 2 | c | none | 0 | abc | 3 |
| 3 | a | 0 | 1 | bca | 3 |
| 4 | b | 1 | 2 | cab | 3 |
| 5 | c | 2 | 3 | abc | 3 |
| 6 | b | 4 | 5 | cb | 3 |
| 7 | b | 6 | 7 | b | 3 |

The interesting step is index 6. The previous `b` is at index 4, and the current window begins at index 3. Since `4 >= 3`, the duplicate is inside the window and `left` jumps to 5.

At index 7, the previous `b` is at index 6, also inside the current window. The boundary moves to 7. The final window has length 1, so the answer remains 3.

Notice that `left` never decreases. Once a prefix is known to contain a duplicate relative to the current right boundary, no later window can validly start inside that discarded prefix.

## The invariant

At the beginning of each iteration, before adding `s[right]`, the window `[left, right - 1]` contains no repeated characters.

After checking the last-seen index and moving `left` when necessary, the new window `[left, right]` also contains no repeated characters:

- If the previous occurrence is outside the old window, adding `c` introduces no duplicate.
- If the previous occurrence is inside the old window, moving `left` to one past it removes that occurrence. Because the old window was unique, there is no other copy of `c` between the new `left` and `right`.

The map is then updated to the current index. The measured length `right - left + 1` is therefore always the length of a valid substring.

For any optimal substring ending at `right`, its left boundary cannot be earlier than the boundary maintained by the algorithm: if it were earlier, it would include a duplicate that the algorithm has already excluded. Therefore, the algorithm measures the longest valid substring ending at each `right`. Taking the maximum over all right boundaries gives the global optimum.

The loop terminates after `right` has visited every index. For an empty input, the loop executes zero times and `best` remains 0.

## Kotlin implementation

The following is the repository implementation, kept unchanged.

```kotlin
class Solution {
    fun lengthOfLongestSubstring(s: String): Int {
        val last = HashMap<Char, Int>()
        var left = 0
        var best = 0
        for (right in s.indices) {
            val c = s[right]
            val prev = last[c]
            if (prev != null && prev >= left) {
                left = prev + 1
            }
            last[c] = right
            best = maxOf(best, right - left + 1)
        }
        return best
    }
}
```

`HashMap<Char, Int>` maps each character to its latest index. A missing key returns `null`, so there is no sentinel index to maintain.

The order of the last three operations matters:

- Move `left` if the previous occurrence is still in the window.
- Store the current index for `c`.
- Measure the new window.

If the map were updated before reading `prev`, the lookup would find the current index and every character would appear to repeat at its own position.

`best` is updated after repairing the window. Measuring before the boundary moves would count an invalid substring.

## Python implementation

The Python implementation follows the same state transitions.

```python
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}
        left = 0
        best = 0
        for right, c in enumerate(s):
            if c in last and last[c] >= left:
                left = last[c] + 1
            last[c] = right
            best = max(best, right - left + 1)
        return best
```

Python dictionary membership distinguishes an absent key from a stored index of zero. That is why `c in last` is used instead of relying on a truthiness check such as `if last.get(c)`.

`enumerate` supplies the current index and character together. The rest of the logic is equivalent to the Kotlin version.

### Character indexing note

For the LeetCode input domain, both implementations use the same character-by-character window model. There is one language detail worth knowing outside this problem: Kotlin `Char` represents a UTF-16 code unit, while Python string iteration yields Unicode code points. If a general-purpose API must treat supplementary Unicode characters (for example, some emoji) as single user-perceived characters, normalize or iterate by Unicode code point or grapheme cluster consistently in both languages. That broader text-segmentation requirement is separate from the stated LeetCode task.

## Complexity analysis

Let:

- \(n\) be the number of characters in `s`.
- \(k\) be the number of distinct characters encountered.

| Operation or resource | Cost | Reason |
|---|---:|---|
| Advance `right` | \(O(n)\) total | Each input position is processed once. |
| Look up `last[c]` | \(O(1)\) average per character | Expected hash-map lookup. |
| Update `last[c]` | \(O(1)\) average per character | Expected hash-map insertion or replacement. |
| Advance `left` | \(O(n)\) total | It only moves forward and never exceeds `n`. |
| Update `best` | \(O(1)\) per character | One integer comparison. |

**Time: \(O(n)\) average.** There is one iteration per character. Hash-map operations are expected constant time, so the total expected time is linear. This is not a strict worst-case guarantee for adversarial hash collisions.

**Auxiliary space: \(O(k)\), at most \(O(n)\).** The map retains one latest index per distinct character encountered. It does not store every substring or a copy of the current window. Since the input allows many possible symbols, it is safer to express the bound as \(O(k)\) rather than assume a tiny fixed alphabet.

The algorithm does not allocate a substring at each step. It stores indices and computes lengths, so substring-copying costs do not appear in the complexity.

## Edge cases worth checking

| Input | Expected output | What it checks |
|---|---:|---|
| `""` | 0 | Empty input leaves `best` unchanged. |
| `"a"` | 1 | A one-character window. |
| `"aaaaa"` | 1 | Every new character forces a boundary jump. |
| `"abcdef"` | 6 | No duplicate occurs, so the window grows to the end. |
| `"abba"` | 2 | A stale occurrence must not move `left` backwards. |
| `"tmmzuxt"` | 5 | The repeated `t` at the end is outside the active window. |
| `"abcabcbb"` | 3 | Repeated jumps preserve the maximum. |

The `"abba"` case is particularly useful. After processing the second `b`, the window starts at index 2. When the final `a` arrives, its previous index is 0. The condition `0 >= 2` is false, so the algorithm keeps `left` at 2. Without this guard, the boundary would incorrectly jump backwards and include a repeated `b`.

## Common mistakes

**Moving `left` to `prev + 1` without checking `prev >= left`.** The map stores history for the whole processed prefix. An old occurrence outside the active window is irrelevant.

**Updating the answer before repairing the window.** The temporary range may contain a duplicate. Only measure after the boundary has been corrected.

**Updating the map before reading the previous index.** This replaces the useful historical index with `right`.

**Treating a subsequence as a substring.** Characters must remain contiguous. For `pwwkew`, `pwke` is not a candidate even though its characters appear in order.

**Using a truthiness check for the Python index.** Index 0 is valid. Use membership or an explicit `None` check.

## When this pattern applies

The same approach is useful when a contiguous range must satisfy a condition and the right boundary advances in one direction. A last-seen map is especially useful when a newly added item can be tied to a previous position and the left boundary can jump directly past that position.

It is not a universal replacement for every sliding window. If validity depends on counts, sums, or several interacting conditions, a frequency map or a different window-maintenance rule may be needed. The key question is whether the state can be repaired incrementally when the right boundary advances.

A useful interview follow-up is to return the actual longest substring rather than its length. Keep the start index whenever `best` increases, then take the final range once the scan finishes. Avoid creating a substring on every iteration.

## Repository solutions

- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0003-longest-substring-without-repeating-characters.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0003-longest-substring-without-repeating-characters.py)
- [LeetCode problem](https://leetcode.com/problems/longest-substring-without-repeating-characters/)

The repository files were read and match the implementations shown above.

## Takeaway

The map remembers where each character last appeared. The window boundary uses that information to skip every start position that would still contain a duplicate. Because both pointers move only forward, the scan stays linear on average.

The detail worth remembering is the guard `prev >= left`. It separates a duplicate inside the active window from a historical occurrence that no longer matters.
