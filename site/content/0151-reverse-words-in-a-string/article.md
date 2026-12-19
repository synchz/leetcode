---
title: 151. Reverse Words in a String
cover: cover.png
source: article.md
---

**Medium · Top Interview 150 · Strings**

Reverse the order of words, remove redundant spaces, and keep the original characters inside each word unchanged.

![Cover: Reverse Words in a String](assets/cover.png)

The interesting part of this problem is not reversing a string. It is deciding what counts as a word boundary and producing a normalized result at the same time.

Given `"  the   sky is blue  "`, the expected result is `"blue is sky the"`. The leading spaces, trailing spaces, and repeated spaces between words disappear. The characters inside each word keep their original order.

The input length is at most `10^4`, and the statement guarantees at least one word. The input contains English letters, digits, and ordinary space characters. Those constraints make a built-in whitespace split a good fit for both Kotlin and Python.

## Understand the transformation

There are two independent requirements:

1. Reverse the sequence of words.
2. Normalize the separators so that exactly one space appears between adjacent output words, with no leading or trailing space.

Do not reverse the characters in each word. For example, `"blue"` remains `"blue"`; only its position relative to `"the"`, `"sky"`, and `"is"` changes.

A useful way to describe the transformation is:

```text
Input:   "  the   sky is blue  "
Words:   ["the", "sky", "is", "blue"]
Reverse: ["blue", "is", "sky", "the"]
Output:  "blue is sky the"
```

The intermediate word list is the important abstraction. Once the input is represented as words rather than characters and separators, the remaining work is straightforward.

## Why split, reverse, and join works

A manual scan can find each word by skipping spaces, recording the next non-space range, and moving to the next separator. That approach is useful when the language does not provide a suitable split operation or when the interviewer asks for tighter control over allocations.

For this problem, a manual scan adds index bookkeeping without changing the asymptotic complexity. The built-in split operation already handles the whitespace normalization needed by the statement.

The solution has three stages:

- **Split:** turn the input into a sequence of words. Leading, trailing, and repeated whitespace does not create empty words.
- **Reverse:** read that sequence from the last word to the first.
- **Join:** construct one output string with a single space between words.

The order matters. Joining before reversing would preserve the original word order. Reversing individual characters would solve a different problem.

## Kotlin solution

The Kotlin implementation trims the input, splits it with a whitespace regular expression, reverses the resulting list, and joins the words with one literal space.

```kotlin
// 151. Reverse Words in a String
// https://leetcode.com/problems/reverse-words-in-a-string/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Split the string on whitespace, which drops extra spaces, reverse the
//   list of words and join them with a single space.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun reverseWords(s: String): String {
        val words = s.trim().split(Regex("\\s+"))
        return words.reversed().joinToString(" ")
    }
}
```

`trim()` removes whitespace at the two ends. `Regex("\\s+")` represents one or more whitespace characters, so a run of spaces between words acts as one delimiter. `reversed()` returns the words in reverse order. `joinToString(" ")` inserts exactly one space between adjacent entries and does not add a separator at either end.

The escaped backslash is worth noticing. The Kotlin string literal contains `\\s+` in source form so that the regular-expression engine receives `\s+`.

## Python solution

Python's `str.split()` with no separator has the whitespace behavior this problem needs. It splits on runs of whitespace and does not return empty entries for leading or trailing whitespace.

```python
# 151. Reverse Words in a String
# https://leetcode.com/problems/reverse-words-in-a-string/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Split the string on whitespace, which drops extra spaces, reverse the
#   list of words and join them with a single space.
#
# Complexity: time O(n), space O(n)

class Solution:
    def reverseWords(self, s: str) -> str:
        words = s.split()
        return " ".join(reversed(words))
```

`words` contains only the non-empty words. `reversed(words)` returns an iterator that visits the list from right to left; it does not create another reversed list. The join operation consumes that iterator and builds the result string.

The Python and Kotlin implementations use different APIs, but their data flow is the same: normalize into words, traverse those words in reverse order, and serialize them with one separator.

## Walk through one input

Consider this input:

```text
s = "  the   sky is blue  "
```

After splitting, the sequence is:

```text
words = ["the", "sky", "is", "blue"]
```

The reverse traversal visits `blue`, `is`, `sky`, and `the`. The join operation places a single space between each adjacent pair.

<figure>
  <img src="assets/reverse-words-flow.gif" alt="Animated trace of splitting the input into four words, traversing the words in reverse order, and building the normalized output blue is sky the." />
  <figcaption>The word list stays unchanged. The output is assembled by visiting it from right to left.</figcaption>
</figure>

The changing output is:

| Reverse step | Word visited | Output so far |
|---:|---|---|
| 1 | `blue` | `blue` |
| 2 | `is` | `blue is` |
| 3 | `sky` | `blue is sky` |
| 4 | `the` | `blue is sky the` |

Notice that the first word appended does not need a leading separator. The join operation handles separators between elements rather than appending one before every word and removing it later.

## Correctness

Let the split result be the sequence of words `W = [w0, w1, ..., wk-1]` in their original left-to-right order.

The split operation produces exactly the input's words because each word is a maximal run of non-space characters. Runs of spaces are delimiters, not words. Trimming in Kotlin removes any whitespace at the ends; Python's separator-free `split()` ignores those ends as part of its normal behavior.

The reverse traversal visits the indices `k-1, k-2, ..., 0`. Therefore, every input word appears exactly once, and the output order is the reverse of the input order. No operation changes the characters within a word.

Finally, joining with the literal separator `" "` places one space between each consecutive pair of visited words. It adds no separator before the first word or after the last word. Thus the result contains all original words in reverse order, preserves each word's spelling, and has exactly the required spacing.

## Complexity analysis

Let `n` be the number of characters in the input string, including spaces, and let `k` be the number of words.

| Stage | Time | Additional storage |
|---|---:|---:|
| Split | `O(n)` | `O(n)` for word data and list entries |
| Reverse traversal | `O(k)` | Kotlin `reversed()` uses `O(k)` references; Python `reversed()` uses an iterator |
| Join | `O(n)` | `O(n)` for the output string |
| **Overall** | **`O(n)`** | **`O(n)`** |

Every input character is examined a constant number of times by splitting, and the total number of characters copied into the output is at most `n`. Since `k <= n`, reversing the word order does not change the linear time bound.

The auxiliary space is `O(n)` because the words and the output require storage proportional to the input. The Kotlin implementation also creates a reversed list of references. Python avoids that extra reversed list by using an iterator, but it still stores the split words and the returned string. The output itself is also `O(n)` and should not be confused with the temporary word storage.

## Edge cases worth checking

| Input | Expected output | What it checks |
|---|---|---|
| `"a"` | `"a"` | One word, no separator needed |
| `"  hello world  "` | `"world hello"` | Leading and trailing spaces |
| `"a   good    example"` | `"example good a"` | Runs of repeated spaces |
| `"Bob Loves Alice"` | `"Alice Loves Bob"` | Word order changes, spelling does not |
| `"one 2 three"` | `"three 2 one"` | Digits are valid word characters |

The statement guarantees at least one word, so an empty input or an all-space input is outside the specified input domain. A defensive general-purpose utility could still define behavior for those inputs, but that is not required by this interface.

## Common mistakes

**Reversing the whole string.** This also reverses the characters inside every word. The required operation changes word order only.

**Using a split mode that preserves empty fields.** Splitting on one literal space can produce empty entries when there are repeated spaces. Those entries can leak into the output unless they are filtered out.

**Joining with the original separator runs.** The output must use one ordinary space between words, regardless of how many spaces appeared in the input.

**Adding a trailing space during a manual build.** If you implement the join yourself, decide whether the separator belongs before each word after the first or after each word except the last. Do not leave cleanup as an accidental final step.

## The in-place follow-up

The problem asks whether a mutable string can be processed in place with `O(1)` extra space. That is a different implementation constraint from the Kotlin and Python solutions above. Both supplied languages expose immutable `String` values through this interface, and both implementations allocate a word list and a result string.

For a mutable character array, the standard approach is:

1. Compact the array from left to right, removing leading and trailing spaces and reducing each internal run of spaces to one.
2. Reverse the entire compacted character range.
3. Reverse each word range independently.

Why does the last step work? Reversing the full sequence reverses both word order and the characters within each word. Reversing each word a second time restores its internal character order while leaving the word order reversed.

For example:

```text
Compacted:          the sky is blue
Reverse all:        eulb si yks eht
Reverse each word:  blue is sky the
```

With a mutable array and careful read/write indices, compaction and both reversal passes take `O(n)` time and `O(1)` auxiliary space. This is not a drop-in replacement for the supplied Kotlin or Python signatures, because their input strings cannot be modified in place.

## When to use this pattern

Use split, reverse, and join when the task is fundamentally about reordering tokens and normalizing delimiters, and the input size makes a linear auxiliary allocation acceptable. It keeps the implementation short and makes the intended transformation easy to review.

Switch to a manual two-pointer scan when you need explicit control over token boundaries, want to avoid a regular expression, or are working with a mutable buffer and an in-place space requirement. The important interview decision is to separate word order from character order, then choose the implementation that matches the language and the space constraint.

## References

- [LeetCode 151: Reverse Words in a String](https://leetcode.com/problems/reverse-words-in-a-string/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0151-reverse-words-in-a-string.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0151-reverse-words-in-a-string.py)
