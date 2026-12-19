## LinkedIn teaser

Reversing a section of a linked list is mostly about choosing the pointer that should stay still.

For LeetCode 92, the original first node of the selected range becomes its tail. Keep that node fixed, then move each following node to the front of the range. The prefix connection stays anchored, and the unprocessed suffix remains reachable after every iteration.

The implementation needs a dummy head, a predecessor pointer, and a fixed segment-tail pointer. Each loop iteration changes three links. The loop runs `right - left` times, so the selected range is reversed without allocating replacement nodes.

The article walks through the pointer updates for `[1, 2, 3, 4, 5]`, proves the loop invariant, and covers the head and tail boundary cases in Kotlin and Python.

When you reverse only part of a singly linked list, which pointer do you keep fixed?

#LeetCode #Kotlin #Python #DataStructures
