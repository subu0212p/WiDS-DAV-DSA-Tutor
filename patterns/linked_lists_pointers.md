# Linked lists and pointer mistakes

## The picture
A linked list is a chain of nodes; each node holds a value and a pointer (reference) to the next node. The last node points to nothing (None in Python, nullptr in C++). To work with a list you walk along it with a pointer: `cur = head; while cur: ...; cur = cur.next`.

## Reversing a list
Keep three pointers: prev (starts as None), cur (starts at head) and nxt. In each step: save nxt = cur.next, point cur.next back to prev, then move prev = cur and cur = nxt. At the end prev is the new head. Losing the saved nxt pointer breaks the chain.

## The dummy head trick
Many operations (deleting the first node, merging two lists) need a special case for the head. A dummy node placed before the head removes the special case: work from dummy, and return dummy.next at the end.

## Fast and slow pointers
Move one pointer one step at a time and another two steps. If there is a cycle they meet (Floyd's algorithm). When the fast one reaches the end, the slow one is in the middle.

## Common bugs
- Reading `cur.next.next` without checking that `cur.next` exists (crash on an odd-length list or a single node).
- Moving the pointer before saving the next node.
- Forgetting to set the new tail's next to None, leaving a cycle.
- In C++: using a node after deleting it, or never deleting nodes (the sanitizer reports these).
