---
title: "LeetCode 30: Substring with Concatenation of All Words"
cover: cover.png
source: article.md
---

*Hard · Top Interview 150 · Sliding window · Frequency counting*

The useful constraint is easy to miss: every word has the same length. That means a candidate concatenation can be divided into fixed-size chunks. Once the string is viewed as chunks, the problem becomes a frequency-constrained sliding window rather than a search over arbitrary substrings.

## Problem statement

Given a string `s` and an array `words` where every word has the same length, return every starting index where a substring of `s` is a concatenation of all words exactly once, in any order.

The concatenated substring must contain exactly `words.length` chunks. Each chunk must equal one complete word, and duplicate words in `words` must appear with the same multiplicity in the substring.

For example:

```text
s = "barfoofoobarthefoobarman"
words = ["bar", "foo", "the"]
output = [6, 9, 12]
```

Each word has length 3. A valid match therefore has length 9. The order is not fixed, but the required frequencies are: `bar: 1`, `foo: 1`, and `the: 1`.

The important constraints are that the words have equal length and that duplicate entries matter. The input guarantees a non-empty `words` array and non-empty words, so reading `words[0]` is valid.

## Why checking every start is wasteful

A direct approach examines every possible start index, takes a substring of total length `wordCount * wordLen`, splits it into chunks, and compares the chunk frequencies with the required frequencies.

Let `n` be the length of `s`, `k` the number of words, and `L` the common word length. There are at most `n - kL + 1` candidate starts. Building and checking a candidate costs work proportional to `kL` if substring creation and hashing are included. This gives roughly `O(nkL)` character work, with additional temporary allocations.

The same characters are repeatedly examined in overlapping candidates. The equal-length property lets us avoid that repetition.

## Turn the string into aligned streams

A word can begin at any character index, but after choosing its starting offset modulo `L`, every following word boundary is exactly `L` characters away.

There are only `L` possible offsets:

- Offset 0: indices `0, L, 2L, ...`
- Offset 1: indices `1, 1 + L, 1 + 2L, ...`
- Continue through offset `L - 1`.

Process each offset as an independent stream of fixed-length chunks. Within one stream, move the right edge forward by one word at a time. The left edge also moves only by complete words.

This covers every possible starting index exactly once because every index has exactly one remainder modulo `L`.

## Frequency maps define validity

Build `need`, the required frequency map, once.

For each offset, maintain:

- `left`: start index of the current window.
- `right`: start index of the next chunk to read.
- `seen`: frequencies of words currently inside the window.
- `count`: number of chunks currently inside the window, including duplicates.

The window is valid when it contains exactly `k` chunks and no word frequency exceeds its required frequency. Since every chunk is checked against `need`, those two conditions imply that all required words are present with exactly the required multiplicities.

### Three transitions

**1. The chunk is not in `need`.** No valid concatenation can include it. Clear `seen`, reset `count`, and move `left` just past the invalid chunk. The next candidate must begin after it.

**2. The chunk is allowed.** Increment its count in `seen` and increment `count`. The window may now contain too many copies of this particular word.

**3. The newest word is overrepresented.** Move `left` right by one chunk at a time. Decrement the outgoing word's count and decrement `count` until the newest word is within its allowed frequency again.

After shrinking, if `count == wordCount`, the window contains exactly the required multiset. Record `left`.

The implementation intentionally does not shrink after recording a match. On the next iteration, the newly added chunk may cause an over-count, and the same shrinking rule restores validity. This is sufficient to find overlapping matches.

## Walk through an example

Use:

```text
s = "barfoofoobarthefoobarman"
words = ["bar", "foo", "the"]
```

The required counts are `bar: 1`, `foo: 1`, `the: 1`. With `L = 3`, process three aligned streams. The offset-zero stream begins:

| Chunk index | Start | Chunk | Window action |
|---:|---:|---|---|
| 0 | 0 | `bar` | Add `bar` |
| 1 | 3 | `foo` | Add `foo` |
| 2 | 6 | `foo` | `foo` is now overrepresented, remove the leftmost `bar` and then the older `foo` as needed until the count is legal |
| 3 | 9 | `bar` | Add `bar` |
| 4 | 12 | `the` | The current window contains `foo`, `bar`, `the`; record index 6 after the actual shrink state is reached |

The key is that the left pointer advances in whole chunks. It never needs to inspect a character inside a word. The next two offsets cover starts that are not multiples of three, producing the remaining matches at indices 9 and 12.

The animated trace in `assets/substring-concatenation-flow.gif` shows the offset-zero stream and the moving window. The static fallback is `assets/flow-static.png`.

## Kotlin implementation

The repository implementation is preserved exactly:

```kotlin
class Solution {
    fun findSubstring(s: String, words: Array<String>): List<Int> {
        val wordLen = words[0].length
        val wordCount = words.size
        val need = HashMap<String, Int>()
        for (w in words) {
            need[w] = (need[w] ?: 0) + 1
        }
        val result = mutableListOf<Int>()
        for (start in 0 until wordLen) {
            var left = start
            val seen = HashMap<String, Int>()
            var count = 0
            var right = start
            while (right + wordLen <= s.length) {
                val word = s.substring(right, right + wordLen)
                if (!need.containsKey(word)) {
                    seen.clear()
                    count = 0
                    left = right + wordLen
                } else {
                    seen[word] = (seen[word] ?: 0) + 1
                    count++
                    while (seen[word]!! > need[word]!!) {
                        val leftWord = s.substring(left, left + wordLen)
                        seen[leftWord] = seen[leftWord]!! - 1
                        count--
                        left += wordLen
                    }
                    if (count == wordCount) {
                        result.add(left)
                    }
                }
                right += wordLen
            }
        }
        return result
    }
}
```

`need` stores the target multiplicity of each word. `seen` stores the multiplicity inside the active window. The outer loop chooses the alignment, and the inner loop advances by `wordLen`.

When a chunk is unknown, `seen.clear()` and `count = 0` discard the previous segment. Setting `left = right + wordLen` moves the next candidate boundary beyond the invalid chunk.

For a known word, the code increments its frequency before checking the limit. The `while` loop removes chunks from the left until the newly added word is no longer overrepresented. It is important to decrement both `seen[leftWord]` and `count`, then advance `left` by exactly `wordLen`.

A full window is identified by `count == wordCount`. Because no word exceeds its required frequency and the window contains exactly the required number of chunks, its multiset must equal `need`.

## Python implementation

The repository implementation is preserved exactly:

```python
from typing import List
class Solution:
    def findSubstring(self, s: str, words: List[str]) -> List[int]:
        word_len = len(words[0])
        word_count = len(words)
        need = {}
        for w in words:
            need[w] = need.get(w, 0) + 1
        result = []
        for start in range(word_len):
            left = start
            seen = {}
            count = 0
            for right in range(start, len(s) - word_len + 1, word_len):
                word = s[right:right + word_len]
                if word not in need:
                    seen.clear()
                    count = 0
                    left = right + word_len
                    continue
                seen[word] = seen.get(word, 0) + 1
                count += 1
                while seen[word] > need[word]:
                    left_word = s[left:left + word_len]
                    seen[left_word] -= 1
                    count -= 1
                    left += word_len
                if count == word_count:
                    result.append(left)
        return result
```

The Python version follows the same state transitions. `range(word_len)` selects each alignment. The inner `range` advances by `word_len`, so each iteration reads one complete chunk.

The `continue` after an unknown word is equivalent to the Kotlin branch: it resets the window and skips the frequency check for a chunk that cannot belong to a match.

Python dictionaries and Kotlin hash maps both provide expected constant-time frequency updates and lookups. The exact string-slicing and substring costs still matter in the complexity analysis.

## Correctness argument

For a fixed offset, consider the chunks processed since the most recent unknown chunk.

**Window invariant:** after each known chunk has been processed and the shrinking loop finishes, every word in the window belongs to `need`, and no word occurs more often than its required frequency.

The invariant holds after an unknown chunk because the window is reset to empty. For a known chunk, adding it can only violate the frequency limit for that newly added word. Removing chunks from the left until that word is within its limit restores the invariant. Removing chunks cannot increase any other word's frequency, so all limits remain satisfied.

If `count == wordCount`, the window has exactly as many chunks as the target concatenation. Every word is allowed and no required frequency is exceeded. If any required word were missing or underrepresented, another required word would have to be overrepresented to reach `wordCount`, contradicting the invariant. Therefore the window is a valid concatenation.

Conversely, any valid concatenation starts at one of the `L` offsets. Its chunks are visited in order by that offset's scan. The algorithm never removes a chunk unless the current window would otherwise exceed a required frequency. When the final chunk of that valid concatenation is read, the window can be reduced to the valid multiset and the algorithm records its left boundary. Thus every valid start is found.

The outer loops cover all offsets, so the algorithm returns every valid starting index.

## Complexity analysis

Let:

- `n` = length of `s`.
- `L` = common word length.
- `k` = number of words.
- `u` = number of distinct words in `words`, where `u <= k`.

**Time: expected `O(nL + kL)` character work.** Building `need` hashes `k` words of length `L`, costing `O(kL)` expected character work. Across all offsets, the right pointer visits at most `n` chunks. Each visited chunk is sliced or extracted and hashed, which costs up to `O(L)`, giving `O(nL)`. The left pointer only moves forward and removes each accepted chunk at most once per offset, so there are at most `O(n)` removals overall, each requiring extraction and a hash-map update on a length-`L` word. That is also `O(nL)` character work. Expected hash-map operations are constant time after hashing; worst-case hash behavior is not constant.

The commonly stated bound is `O(nL + kL)`, often written `O(nL)` when `kL <= n` under the constraints needed for a possible match. The more explicit form keeps the cost of building the frequency map visible.

**Auxiliary space: `O(kL)` characters for stored word keys, plus `O(u)` map entries and `O(L)` transient substring storage.** The result list is output storage and is not included. In languages where substring objects share the original backing string, transient and key-storage details differ; the algorithmic map still contains at most `u` distinct words. `seen` never needs more distinct keys than the words encountered in the current valid segment, which is bounded by the input's distinct word set.

## Edge cases

| Case | Input | Expected output | What it checks |
|---|---|---|---|
| One word | `s = "word", words = ["word"]` | `[0]` | Minimum valid concatenation |
| No match | `s = "abcdef", words = ["ab", "cd"]` | `[0]` | Actually this is a match, so use a nonmatching example such as `s = "abef"` for `[]` |
| Duplicate words | `s = "aaaaaa", words = ["aa", "aa"]` | `[0, 1, 2]` | Required multiplicity and overlapping results |
| Invalid chunk between segments | `s = "barxxxfoo", words = ["bar", "foo"]` | `[]` | Reset after an unknown word |
| Multiple alignments | `s = "xbarfoo", words = ["bar", "foo"]` | `[1]` | Offset other than zero |
| Too short | `s = "bar", words = ["bar", "foo"]` | `[]` | No complete concatenation can fit |

The no-match row is intentionally written with the corrected input `s = "abef"`; `s = "abcdef"` with `["ab", "cd"]` is a valid match at index 0.

## Common mistakes

- **Checking only offset zero.** A valid concatenation can begin at any character index. Every remainder modulo `wordLen` must be processed.
- **Using a set instead of frequencies.** `["foo", "foo", "bar"]` requires two occurrences of `foo`. A set loses that information.
- **Shrinking on every excess word without updating both counters.** The map and `count` must describe the same active window.
- **Resetting to `right` instead of `right + wordLen`.** The unknown chunk itself cannot begin a valid window, so the next boundary must be after it.
- **Advancing by one character.** The scan is over aligned chunks. Character-by-character movement breaks the chunk boundaries for the current offset.
- **Assuming a match ends the scan.** Matches can overlap, so continue scanning.

## Trade-offs and follow-up questions

This approach is a good fit when all words have one common length. If word lengths differ, there is no single fixed chunk alignment, and this exact window structure no longer applies.

A follow-up is to reduce repeated substring allocation by mapping each distinct word to an integer ID and tokenizing chunks to IDs. That can reduce repeated string hashing in implementations where substring creation is expensive, but it adds preprocessing and a separate lookup step. The frequency invariant remains the same.

Another useful question is whether result order matters. The current outer-offset traversal does not guarantee globally sorted indices. The problem accepts the returned indices without requiring sorted order. If a caller needs ascending order, sort the result, adding `O(r log r)` time for `r` matches.

## References

- [LeetCode 30: Substring with Concatenation of All Words](https://leetcode.com/problems/substring-with-concatenation-of-all-words/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0030-substring-with-concatenation-of-all-words.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0030-substring-with-concatenation-of-all-words.py)

## Visual assets

- Cover: `assets/cover.png`
- Animated walkthrough: `assets/substring-concatenation-flow.gif`
- Static fallback: `assets/flow-static.png`
