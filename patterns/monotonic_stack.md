# Monotonic stack and deque

## The idea
For "next greater element", "previous smaller element", "largest rectangle in a histogram" and similar problems, keep a stack of indices whose values are always increasing (or decreasing) from bottom to top. When a new element breaks the order, pop elements off: each popped element has just found its answer (the new element). Every index is pushed once and popped at most once, so the whole thing is O(n).

## Next greater element, step by step
Go from left to right. While the stack is not empty and the value at the top is smaller than the current value, pop the top: its next greater element is the current value. Then push the current index. Indices still on the stack at the end have no greater element to the right: their answer is -1.

## Going from the right instead
You can also go from right to left: pop everything that is smaller than or equal to the current value (they can never be anyone's answer again), the top of the stack (if any) is the answer, then push the current value. Both directions are correct; they look different but do the same work.

## Monotonic deque for sliding window maximum
Keep indices in a deque with decreasing values. Remove from the back the elements smaller than or equal to the new one, add the new one, and remove the front if it has left the window. The front is always the maximum of the window.

## Common bugs
- Forgetting `while stack and ...`: reading the top of an empty stack crashes (IndexError) or reads garbage in C++.
- Using `<` where `<=` is needed (or the other way) when equal values are allowed: "next greater" means strictly greater.
- Pushing values instead of indices when the answer needs positions.
- Removing the front of the deque one step late, so the window is one element too wide.
