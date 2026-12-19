## Verification checklist

When checking an implementation, compare structure and identity rather than only serialized values:

1. The output has the same number of nodes and the same values in `next` order.
2. No copied node is the same object as any original node.
3. For every original node `u`, the copied node `M[u]` points to `M[u.next]` and `M[u.random]`, preserving nulls.
4. The original `next` and `random` references are unchanged.

The supplied Kotlin and Python files in the repository use the two-pass map strategy described above. The links below point to those exact implementations.
