# 8.0 Pattern Primer: LIFO, FIFO, and the Monotonic Stack

A **stack** enforces last-in, first-out (LIFO) discipline: the element pushed most recently is the first element removed. A **queue** enforces first-in, first-out (FIFO) discipline: the earliest element inserted is the first element removed. This ordering distinction governs the frontier each structure maintains: a stack tracks the most recent active context, whereas a queue preserves the oldest pending state. Both disciplines appear in tree and graph traversal through the depth-first recursion stack and the breadth-first search queue in [Chapter 5](../ch05-trees/index.md) and [Chapter 6](../ch06-graphs/index.md).

<figure>
<img src="../figures/ch08_pattern_primer.svg" alt="LIFO, FIFO, and the Monotonic Stack diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

In a monotonic stack sweep, every element is pushed once and popped at most once. Although an inner `while` loop appears inside the outer scan, the total number of pop operations across the entire input cannot exceed $n$, yielding $O(n)$ amortized time.

</div>

The problems in this chapter organize into three primary structural patterns.

## Technique 1: Pair Matching

In pair-matching problems, each newly arriving token resolves the most recently encountered unresolved token. Valid Parentheses ([8.1](valid-parentheses.md)) and Evaluate Reverse Polish Notation ([8.6](evaluate-reverse-polish-notation.md)) push operands or opening delimiters onto a stack and pop them when a matching partner or operator arrives. LIFO ordering enforces nested structure directly: the most recently pushed opening delimiter is always the one that an incoming closing delimiter must match.

## Technique 2: Auxiliary State Propagation

A stack can store auxiliary metadata alongside each primary value. [Min Stack](min-stack.md) maintains a parallel stack of running minimums so that each push records the minimum across all elements currently at or below that depth. Stack design problems ([8.2](min-stack.md), as well as Flatten Nested List Iterator and Design A Stack With Increment Operations in the repository) follow this pattern: constant-time queries follow from selecting the exact invariant to store alongside each entry.

## Technique 3: The Monotonic Stack

The defining pattern of this chapter maintains a sorted invariant across the elements currently stored on the stack:

> **Maintain a monotonic order on the stack** by repeatedly popping every element that violates the order before pushing the incoming element.

```kotlin
for (x in items) {
    while (stack.isNotEmpty() && violatesOrder(stack.last(), x)) stack.removeLast()
    stack.addLast(x)
}
```

Because each element is pushed once and popped at most once, the complete sweep runs in **amortized $O(n)$** time despite the nested `while` loop. Three canonical applications recur across algorithmic problems:

- **Next greater or smaller element** ([8.3](daily-temperatures.md), [8.4](next-greater-element-ii.md)): while the incoming value `x` exceeds the stack top, `x` is the next greater element for that top entry, which is resolved and popped. The stack holds unresolved candidates in non-increasing order.
- **Span and visibility queries** ([8.14](online-stock-span.md), [8.27](buildings-with-an-ocean-view.md), and Visible People): the count of popped elements directly determines the answer for the incoming element.
- **Largest rectangle** ([8.5](largest-rectangle-in-histogram.md)): popping a bar supplies the rectangle height, while the distance between the incoming smaller bar and the new stack top supplies the width. Because width calculations depend on positions, the stack stores *indices* rather than raw values.

**Pattern recognition:** Whenever a problem asks, for every element, to locate the nearest preceding or succeeding element that is larger or smaller, a monotonic stack replaces an $O(n^2)$ nested scan with an $O(n)$ single pass.

## Complexity Analysis

Across the entire traversal, every element is pushed once and popped at most once, establishing $O(n)$ time complexity and $O(n)$ auxiliary space for the stack. The central design choices are *what representation to store* (indices versus values, as illustrated in [8.5](largest-rectangle-in-histogram.md)) and *which monotonicity direction to enforce* (increasing versus decreasing, determined by whether the query seeks a smaller or larger boundary).
