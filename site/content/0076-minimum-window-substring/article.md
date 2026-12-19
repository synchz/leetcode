---
title: "LeetCode 76: Minimum Window Substring"
cover: lc076-cover.png
source: article.md
---

**Hard · Top Interview 150 · Sliding Window · Hash Table · Two Pointers**

The hard part of Minimum Window Substring is not moving two pointers. It is deciding exactly when a window has enough copies of every required character, and knowing which removal makes it invalid.

The implementation below tracks that condition with one counter: `missing`. It starts at the length of `t`, decreases only when an incoming character satisfies an outstanding requirement, and increases when removing a character makes a requirement unsatisfied. That lets the algorithm process the source string in linear time.

![LeetCode 76 cover: a source string with the minimum window BANC highlighted.](assets/lc076-cover.png)

## Problem statement

Given two strings, `s` and `t`, return the shortest contiguous substring of `s` that contains every character in `t`, including duplicate occurrences. Return an empty string if no such substring exists.

For example:

```text
s = "ADOBECODEBANC"
t = "ABC"

output = "BANC"
```

The window must contain the required frequency of each character. If `t` is `"AABC"`, a valid window needs at least two `A` characters, one `B`, and one `C`. A window with only one `A` is not valid.

The official constraints allow both strings to contain up to 100,000 uppercase and lowercase English letters. That rules out checking every possible substring and rescanning it for validity. The follow-up asks for an `O(m + n)` algorithm, where `m = s.length` and `n = t.length`.

Problem: [LeetCode 76, Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/)

## Why checking every substring is too expensive

A direct solution can enumerate every start and end position, then count the characters in each candidate substring. There are `m(m + 1) / 2` possible substrings. If each candidate is checked by scanning its contents, the total work can reach cubic time. Even if a frequency structure makes each validity check cheaper, enumerating all ranges still costs quadratic time.

The repeated work is the problem. Adjacent candidates overlap heavily. When the right boundary moves by one character, most of the previous window remains unchanged. When a valid window is shortened from the left, only one character leaves.

The sliding-window solution reuses that state. It keeps one mutable frequency balance and moves each boundary only forward.

## The frequency balance

Build a frequency count from `t`. For every character `c`, `need[c]` initially stores how many copies are required.

The same structure is then adjusted as the window moves:

- A positive value means the current window is still missing that many copies of `c`.
- Zero means the window has exactly enough copies.
- A negative value means the window contains extra copies.

This is why the map is called `need`, even though some values become negative. It is a balance between the target frequency and the current window frequency, not a count of the window alone.

The second piece of state is `missing`. It counts the total number of required character occurrences that have not yet been supplied by the current window. It begins at `t.length`, not at the number of distinct characters in `t`.

That distinction handles duplicates without another loop or a separate count of matched character types.

### Adding a character

Suppose the next source character is `c`.

```text
if need[c] > 0:
    missing -= 1
need[c] -= 1
```

Check the balance before decrementing it. If `need[c]` is positive, the window still needs this occurrence, so the new character satisfies one requirement. If the value is zero or negative, the character is extra and does not change `missing`.

The balance is decremented in both cases because the character is now part of the window.

### Removing a character

When the window is valid, try removing its leftmost character:

```text
need[leftChar] += 1
if need[leftChar] > 0:
    missing += 1
left += 1
```

The increment restores one unit of the target balance. If the resulting value becomes positive, the window no longer contains enough copies of that character. `missing` increases, and the contraction loop stops.

If the value remains zero or negative, the window still has enough copies. The left boundary can move again.

## The invariant that makes the loop work

At the start of each outer-loop iteration, the current window is the range from `left` through the previous right index. After adding `s[right]`, the balance represents the target frequency minus the frequency inside the updated window.

The key invariant is:

> `missing` equals the number of target character occurrences that the current window still lacks.

Therefore:

- `missing > 0` means the window is invalid.
- `missing == 0` means the window covers all of `t`.
- `missing` never becomes negative.

The algorithm records a candidate only while `missing == 0`. It then removes characters from the left until one required occurrence is lost. The next outer iteration expands the right boundary again.

The window is allowed to contain unrelated characters and surplus copies. Those characters are precisely what the contraction loop tries to discard.

## Walk through the example

Use the official example:

```text
s = "ADOBECODEBANC"
t = "ABC"
```

The target needs one `A`, one `B`, and one `C`. Initially, `missing = 3`.

The first valid window appears when the scan reaches index 5:

```text
A D O B E C
```

It has length 6. Removing the first `A` makes the window invalid, so the left boundary advances to index 1.

The scan continues until it reaches the second `A` at index 10 and the next `C` at index 12. The window becomes valid again. The earlier `B` at index 3 can be removed because another `B` at index 9 is already inside the window. The earlier `C` can also be removed because the final `C` is present.

The contraction continues until the window is `BANC`. Removing its `B` would leave no required `B`, so the loop stops.

| Stage | Current valid window | Range | Length | Action |
| --- | --- | ---: | ---: | --- |
| First coverage | `ADOBEC` | `[0, 5]` | 6 | Record, then remove `A` |
| Second coverage | `DOBECODEBA` | `[1, 10]` | 10 | Remove surplus `D`, `O`, and the earlier `B` |
| Final coverage | `ECODEBANC` | `[4, 12]` | 9 | Remove surplus `E`, `C`, `O`, `D`, `E` |
| Minimum | `BANC` | `[9, 12]` | 4 | Record, then removing `B` makes it invalid |

![Animated walkthrough of the right expansion and left contraction.](assets/lc076-operation-flow.gif)

*The right boundary adds one character at a time. When `missing` reaches zero, the left boundary moves while the window remains valid. The best window is updated before each removal.*

The smallest window is `s[9..12]`, which is `"BANC"`.

## Kotlin solution

The Kotlin implementation uses an `IntArray(128)` because the problem restricts input to uppercase and lowercase English letters. The array gives direct constant-time access to each ASCII character count.

```kotlin
class Solution {
    fun minWindow(s: String, t: String): String {
        val need = IntArray(128)
        for (c in t) need[c.code]++
        var missing = t.length
        var left = 0
        var bestStart = 0
        var bestLen = s.length + 1
        for (right in s.indices) {
            val c = s[right].code
            if (need[c] > 0) missing--
            need[c]--
            while (missing == 0) {
                if (right - left + 1 < bestLen) {
                    bestLen = right - left + 1
                    bestStart = left
                }
                val leftChar = s[left].code
                need[leftChar]++
                if (need[leftChar] > 0) missing++
                left++
            }
        }
        return if (bestLen > s.length) "" else s.substring(bestStart, bestStart + bestLen)
    }
}
```

The initial pass over `t` builds the required counts. The outer loop visits every index of `s` once. The `if (need[c] > 0)` check must happen before `need[c]--`, because it determines whether this incoming occurrence satisfies a missing requirement.

Inside the contraction loop, the candidate length is checked before removing the leftmost character. This ordering matters: the current window is valid at that point, and it may be the shortest one seen so far. The left character is then restored to the balance. If its count becomes positive, a required occurrence is missing and the loop ends.

`bestLen` starts at `s.length + 1`. If it still exceeds the source length after scanning, no valid window was found. Otherwise, the saved start and length identify the answer.

## Python solution

Python uses a dictionary because it does not need a fixed-size character array. The logic and update order are the same.

```python
class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = {}
        for c in t:
            need[c] = need.get(c, 0) + 1
        missing = len(t)
        left = 0
        best_start = 0
        best_len = len(s) + 1
        for right, c in enumerate(s):
            if need.get(c, 0) > 0:
                missing -= 1
            need[c] = need.get(c, 0) - 1
            while missing == 0:
                if right - left + 1 < best_len:
                    best_len = right - left + 1
                    best_start = left
                left_char = s[left]
                need[left_char] += 1
                if need[left_char] > 0:
                    missing += 1
                left += 1
        return "" if best_len > len(s) else s[best_start:best_start + best_len]
```

`need.get(c, 0)` returns zero for a character that has not appeared in `t`. Decrementing that value makes it negative, which records an extra character in the window. When the character is removed, incrementing the same key brings the balance back toward zero.

The dictionary entry exists for every character removed from the window because every character was added during the right-boundary scan first. The slice at the end creates the returned substring.

## Correctness argument

Consider any valid window ending at a fixed right index `r`.

The outer loop reaches `r` and adds `s[r]`. Before this addition, the balance describes the previous window. The add operation decrements `missing` exactly when the incoming character fills one outstanding target occurrence. Therefore, after the update, `missing == 0` if and only if the window contains at least the required frequency of every character in `t`.

While the window is valid, the algorithm records its length and then removes the leftmost character. If `missing` remains zero, the reduced window is also valid and is shorter, so it is the only candidate worth considering for that same right boundary. If `missing` becomes positive, removing any additional character cannot restore validity, because further removals cannot add a missing occurrence. The contraction loop therefore stops at the shortest valid window ending at `r`.

Every possible right boundary is processed. For each one, the algorithm examines the shortest valid window ending there, if one exists. Any globally minimum valid window has some right boundary `r`; the algorithm considers a window ending at `r` that is no longer than it. Thus the recorded minimum is no longer than any valid candidate. Since every recorded candidate is itself valid, the returned window is a minimum valid window.

If no candidate is recorded, no valid window exists and the function returns an empty string.

## Complexity analysis

Let:

- `m` be the length of `s`.
- `n` be the length of `t`.
- `k` be the number of distinct characters represented in the frequency structure.

| Operation | Time |
| --- | ---: |
| Build target frequencies | `O(n)` |
| Expand the right boundary | `O(m)` total |
| Contract the left boundary | `O(m)` total |
| Return the selected substring | `O(L)` for result length `L` |

**Total time: `O(m + n)`.** Each source index is added once. Each source index can be removed from the left at most once. The nested `while` loop does not make the algorithm quadratic because `left` only moves forward and can advance at most `m` times.

**Auxiliary space: `O(1)` for this problem's fixed alphabet.** Kotlin allocates 128 integer counters. Python stores at most the distinct characters encountered from the fixed English-letter alphabet, so its dictionary is also bounded by a constant for the stated constraints. The returned substring requires `O(L)` output storage; that is separate from auxiliary algorithm state.

If the problem allowed an unbounded Unicode character set, the Python dictionary would use `O(k)` auxiliary space. The fixed ASCII array in this Kotlin implementation would also need to be replaced or guarded for code points outside its supported range.

## Edge cases worth checking

| Input | Expected | Why |
| --- | --- | --- |
| `s = "a", t = "a"` | `"a"` | The only character satisfies the target |
| `s = "a", t = "aa"` | `""` | One occurrence cannot satisfy two required copies |
| `s = "abc", t = "d"` | `""` | A required character never appears |
| `s = "aa", t = "aa"` | `"aa"` | Duplicate target characters must both be present |
| `s = "ab", t = "b"` | `"b"` | The best window can be at the end |
| `s = "bba", t = "ab"` | `"ba"` | The extra leading `b` must be removed |
| `s = "ADOBECODEBANC", t = "ABC"` | `"BANC"` | The official example |

A useful extra check is a target containing repeated letters, such as `t = "AABC"`. This catches implementations that track only how many distinct target characters have appeared rather than how many required occurrences remain.

## Common mistakes

**Counting matched character types instead of required occurrences.** A counter of distinct characters can say that `A` is present even when the target requires two copies. Here, `missing` counts occurrences, so duplicates are handled naturally.

**Decrementing `missing` for every incoming character.** Extra characters do not satisfy new requirements. Check whether `need[c]` is positive before decrementing the balance.

**Incrementing `missing` whenever a character leaves.** Removing an extra copy does not make a valid window invalid. Increment the counter only when the restored balance becomes positive.

**Updating the answer after removing the left character.** The candidate is valid before removal. Record its length first, then remove the character and decide whether contraction can continue.

**Using `<=` when comparing candidate lengths.** The official test data guarantees a unique minimum window. The supplied code uses `<`, preserving the first window if equal-length candidates are encountered. This is a sensible tie behavior and does not affect the unique-answer requirement.

## Trade-offs and interview follow-ups

The `missing` counter is compact because the problem asks for the total required multiplicity. Another common implementation tracks how many distinct characters have reached their required frequency, often using `have` and `formed`. That version is useful when the validity condition is based on per-character thresholds or when you want to expose which distinct requirements are satisfied. It needs a separate count of distinct target characters and careful threshold-crossing checks.

For this problem, tracking missing occurrences makes the removal logic especially direct. I prefer it because the invariant maps exactly to the number of target characters still absent, including duplicates.

A natural follow-up is to return the start and end indices instead of the substring. That avoids allocating the result until the caller needs it. Another is to adapt the solution to a larger character domain. The sliding-window reasoning stays the same, but the frequency structure must support the input's actual character range.

## Source code

The article explains the committed implementations:

- [Kotlin source: `0076-minimum-window-substring.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0076-minimum-window-substring.kt)
- [Python source: `0076-minimum-window-substring.py`](https://github.com/synchz/leetcode/blob/main/python/0076-minimum-window-substring.py)
- [Official problem statement](https://leetcode.com/problems/minimum-window-substring/)

Both repository implementations use the same `need` balance, `missing` occurrence count, left contraction condition, and best-window update order described above.
