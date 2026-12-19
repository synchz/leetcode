---
title: "LeetCode 49: Group Anagrams with a Canonical Sorted Key"
cover: lc49-cover.png
source: article.md
---

*Sorting each word gives every anagram the same representation, which turns grouping into a hash map lookup.*

![LeetCode 49 cover: words mapped to their sorted-character keys](assets/lc49-cover.png)

**Problem:** [49. Group Anagrams](https://leetcode.com/problems/group-anagrams/)  
**Difficulty:** Medium  
**Study plan:** Top Interview 150  
**Pattern:** Hash map + canonicalization

## The problem

Given an array of strings, place words that are anagrams of one another into the same group. The order of the groups and the order of words inside each group do not matter.

Anagrams contain the same characters with the same frequencies. Their character order can differ.

For example:

```text
Input:
["eat", "tea", "tan", "ate", "nat", "bat"]

One valid output:
[
  ["eat", "tea", "ate"],
  ["tan", "nat"],
  ["bat"]
]
```

The constraint that matters for this implementation is that each string contains only lowercase English letters and has a maximum length of 100. The input can contain up to 10,000 strings. The supplied solution uses sorting to normalize each word before looking it up in a map.

Other valid output orders are possible. A hash map does not promise a particular iteration order, and the problem explicitly allows any order.

## The key observation: anagrams share a canonical form

Consider `eat`, `tea`, and `ate`.

Their original character sequences differ, but sorting the characters produces the same string:

| Original word | Sorted key |
|---|---|
| `eat` | `aet` |
| `tea` | `aet` |
| `ate` | `aet` |
| `tan` | `ant` |
| `nat` | `ant` |
| `bat` | `abt` |

The sorted string is a canonical representation of the word's character multiset. Every permutation of the same characters produces the same sorted sequence.

That gives us a direct map design:

- **Key:** the word with its characters sorted.
- **Value:** the list of original words that produce that key.

We do not need to compare a new word with every word already seen. We calculate its key and append it to the one corresponding group.

## Why pairwise comparison does unnecessary work

A straightforward approach is to take each word and compare it with the words already placed into groups. To decide whether two words are anagrams, we could sort both and compare their sorted forms.

That repeats comparisons. With `n` input strings, a pairwise strategy can perform \(O(n^2)\) comparisons. If each comparison sorts strings of maximum length \(k\), the total can reach \(O(n^2 k \log k)\).

The map avoids this repeated search. Each input word is normalized once, then used for one expected constant-time map insertion after its key is built.

## Algorithm

1. Create an empty hash map from sorted strings to mutable lists of original strings.
2. Visit every word in the input.
3. Convert the word to a sorted-character key.
4. Retrieve the list for that key, creating an empty list if the key is new.
5. Append the original word to that list.
6. Return the map's values as the grouped result.

The original word is appended, not the sorted key. The key is only an index used to find the right group.

### Walk through the example

Start with:

```text
strs = ["eat", "tea", "tan", "ate", "nat", "bat"]
groups = {}
```

Process each word in input order.

| Step | Word | Key | Map after append |
|---:|---|---|---|
| 1 | `eat` | `aet` | `aet → [eat]` |
| 2 | `tea` | `aet` | `aet → [eat, tea]` |
| 3 | `tan` | `ant` | `aet → [eat, tea]`, `ant → [tan]` |
| 4 | `ate` | `aet` | `aet → [eat, tea, ate]`, `ant → [tan]` |
| 5 | `nat` | `ant` | `aet → [eat, tea, ate]`, `ant → [tan, nat]` |
| 6 | `bat` | `abt` | `aet → [eat, tea, ate]`, `ant → [tan, nat]`, `abt → [bat]` |

The first insertion creates a group for `aet`. When `tea` arrives, its key already exists, so it joins that group. `tan` creates a separate `ant` group. The same lookup-and-append operation handles the remaining words.

![Animated flowchart showing each word being sorted into a key and appended to its map group](assets/lc49-operation-flow.gif)

*Each iteration changes only the group associated with the current sorted key.*

If a destination does not support animated images, use `assets/lc49-flow-trace.png` in the same position. The static trace records the map after every input word.

## Kotlin solution

Source: [`kotlin/0049-group-anagrams.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0049-group-anagrams.kt)

```kotlin
class Solution {
    fun groupAnagrams(strs: Array<String>): List<List<String>> {
        val groups = HashMap<String, MutableList<String>>()
        for (word in strs) {
            val key = String(word.toCharArray().sortedArray())
            groups.getOrPut(key) { mutableListOf() }.add(word)
        }
        return groups.values.toList()
    }
}
```

`groups` maps each canonical key to a mutable list. The key expression converts the word to a character array, sorts that array, and constructs a new string from the sorted characters.

`getOrPut` is the important map operation here. If the key already exists, it returns the existing list. If it does not, the lambda creates a mutable list and stores it under that key. The following `add(word)` appends the original input word in either case.

Finally, `groups.values.toList()` returns a list containing the map's group lists. It does not sort the groups, and it does not need to because the problem permits any output order.

## Python solution

Source: [`python/0049-group-anagrams.py`](https://github.com/synchz/leetcode/blob/main/python/0049-group-anagrams.py)

```python
from collections import defaultdict
from typing import List

class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        groups = defaultdict(list)
        for word in strs:
            key = "".join(sorted(word))
            groups[key].append(word)
        return list(groups.values())
```

`defaultdict(list)` creates an empty list the first time a key is accessed. That removes the explicit existence check used by a regular dictionary.

Python's `sorted(word)` returns a list of the word's characters in sorted order. `"".join(...)` converts that list back into a string, which is immutable and hashable, so it can be used as a dictionary key.

The original `word` is appended to the list. Returning `list(groups.values())` creates the outer result list while preserving the group lists.

## Why the algorithm is correct

The key property is:

> Two strings have the same sorted-character key if and only if they contain the same characters with the same frequencies.

We can use that property to prove that the map creates exactly the required groups.

**Every pair placed in one group is an anagram.** A map entry is selected by the sorted-character key. If two words are appended to the same entry, their keys are equal. Sorting preserves every character and its frequency, so the two words contain the same multiset of characters. They are therefore anagrams.

**Every pair of anagrams is placed in one group.** Anagrams contain the same characters with the same frequencies. Sorting those characters produces the same sequence, so both words calculate the same key. The map sends both to the same list.

**Every input word is retained once.** The loop visits each input element once and appends that original word exactly once. No branch skips an input word, and no operation removes an earlier word.

Together, these properties establish that each group contains exactly one anagram class and that all input strings appear in the output.

The loop terminates because its index-free iteration advances through a finite input array. Once all `n` words have been processed, the map contains every group.

## Complexity analysis

Let:

- \(n\) be the number of input strings.
- \(k_i\) be the length of the string at input position \(i\).
- \(k\) be the maximum string length.
- \(S = \sum_{i=1}^{n} k_i\) be the total number of input characters.

For each word, the implementation sorts its characters. Sorting a word of length \(k_i\) takes \(O(k_i \log k_i)\). Constructing the key takes \(O(k_i)\). Hashing and inserting the key takes expected \(O(k_i)\) work for the string hash and expected constant-time table access after hashing.

The total expected running time is therefore:

\[
O\left(n + S + \sum_{i=1}^{n} k_i \log k_i\right)
\]

A convenient upper bound using the maximum word length is:

\[
O(n \cdot k \log k)
\]

This is the sorting-based approach. With the stated maximum length of 100, sorting each word is a practical choice.

**Space:** The map stores one canonical key per distinct anagram group. Across all keys, the total key characters are at most \(S\). The group lists store references to the original strings, with \(n\) total entries. The total space occupied by the returned grouping structure and keys is \(O(S+n)\). The per-word character array and sorted representation require up to \(O(k)\) temporary space while processing a word. The input strings themselves are not copied into new strings for the group values.

The map operations are expected constant time at the table level, not worst-case constant time independent of key length. Hashing a string depends on its length, and pathological hash collisions can affect hash table behavior.

## Edge cases worth checking

| Input | Expected grouping | What it checks |
|---|---|---|
| `[""]` | `[[""]]` | Empty strings share the empty key. |
| `["a"]` | `[["a"]]` | A single input is returned in one group. |
| `["ab", "ba"]` | `[["ab", "ba"]]` | Different order, same characters. |
| `["a", "ab", "abc"]` | Three separate groups | Different character counts produce different keys. |
| `["eat", "eat"]` | `[["eat", "eat"]]` | Duplicate input values are retained. |

The empty string is handled without a special case. Sorting it produces an empty key, and the map stores it like any other key.

A common mistake is to append the sorted key instead of the original word. That would return normalized strings and lose the original input order inside each word. Keep the key and value roles separate.

Another mistake is to assume that the result must preserve group order. `HashMap` and Python dictionaries have different iteration-order guarantees, and the problem does not require either ordering. Tests should compare groups without relying on the outer list order.

## Sorting keys versus frequency keys

The constraints allow another canonical representation: a 26-element character-frequency vector. For each word, count the occurrences of `a` through `z`, then use that count vector as the key. In Python, the vector must be converted to a tuple before it can be used as a dictionary key.

That approach takes \(O(S + 26n)\), which simplifies to \(O(S+n)\), because the alphabet size is fixed. It avoids sorting each word.

There is a trade-off. A frequency key requires counting all 26 slots and constructing a stable key for every word. The supplied sorting solution is shorter and directly expresses the canonicalization rule. Given the maximum word length of 100, I prefer keeping the supplied sorting implementation unless profiling or a larger input domain gives a reason to change it.

The fixed 26-character representation also depends on the lowercase-English constraint. If the input expands to arbitrary Unicode, the frequency-key design needs a different representation. Sorting remains applicable, although character semantics and normalization need to be defined carefully.

## Interview follow-ups

**Can the result be deterministic?** Yes. Sort the words inside each group and sort the groups by their first word after building the map. That adds output-ordering work and is unnecessary for the original problem.

**Can we avoid sorting each word?** Yes. Use character frequencies as the key. This improves the asymptotic time for a fixed alphabet, at the cost of building a frequency representation for every input.

**What if the input is streamed?** The map can be maintained incrementally as words arrive. The full grouped result still requires storage for all words unless groups are emitted under an external ordering or lifecycle rule.

**What if the strings are Unicode?** Define whether canonically equivalent Unicode sequences should count as the same word. If so, normalize them before deriving the key. Also decide whether sorting code units, code points, or grapheme clusters matches the product requirement. The LeetCode constraint avoids this ambiguity by limiting input to lowercase English letters.

## References and implementations

- [LeetCode 49: Group Anagrams](https://leetcode.com/problems/group-anagrams/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0049-group-anagrams.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0049-group-anagrams.py)

The two repository implementations match the code shown above. The archive includes the source files and the repository MIT license for attribution.
