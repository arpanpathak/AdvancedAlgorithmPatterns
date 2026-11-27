# 15.0 Pattern Primer: The Moving Window

A sliding window consists of **two indices delimiting a contiguous range** paired with a **running state** that updates in $O(1)$ amortized time per step rather than being recomputed from scratch for each range. Concretely, consider finding the maximum sum of any 3 consecutive elements in `[1, 12, -5, -6, 50]`. The first window `[1, 12, -5]` sums to `8`; shifting one step right to `[12, -5, -6]` keeps `12` and `-5` untouched, so the new sum is `8 + (-6) - 1 = 1` in two operations rather than re-adding all three entries. The central design decision across every sliding-window problem is determining *when the left boundary advances*.

<figure>
<img src="../figures/ch15_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea">
<span class="label">Key idea</span>

For an input of length $n$, every sliding window algorithm achieves linear time by exploiting monotonicity: as the right endpoint advances, each element enters the window once and leaves at most once, so the total number of boundary updates across the entire traversal is bounded by $2n$. Physically, `right` takes $n$ steps forward and `left` takes at most $n$ steps forward, never moving backward.

</div>

## Window Taxonomy at a Glance

Before choosing an implementation, identify the predicate monotonicity and the window-length constraint. The table below classifies the four structural families developed across this chapter.

| Window Family | Left-Pointer Rule | Running State | Per-Step Cost | Representative Problem |
|---------------|-------------------|---------------|---------------|------------------------|
| Fixed-size | Arithmetic (`left = right - k + 1`) | Sum, vowel count, or 26-slot frequency array | $O(1)$ | [15.4](maximum-average-subarray.md), [15.8](permutation-in-string.md) |
| Variable-size (shrink-until-valid) | Conditional `while` or single-step `if` | Frequency map, `formed` counter, or zero budget | $O(1)$ amortized | [15.2](minimum-window-substring.md), [15.5](minimum-size-subarray-sum.md) |
| Last-index jump | Direct jump (`left = max(left, prev + 1)`) | Direct-addressed array or map of last positions | $O(1)$ worst-case | [15.1](longest-substring-without-repeating-characters.md) |
| Monotonic deque | Front expiration + back dominance eviction | Deque of candidate indices with monotone values | $O(1)$ amortized | [15.6](sliding-window-maximum.md) |

<div class="callout warn">
<span class="label">Watch out</span>

A variable-size sliding window requires a monotone predicate: expanding the window must move the state monotonically in one direction, and contracting must move it in the opposite direction. When negative numbers appear in a subarray-sum problem, removing a negative element increases the sum, violating monotonicity and invalidating greedy left-pointer contraction.

</div>

## Fixed-Size Windows

In a fixed-size window, the length remains exactly `k` at every step: `right` advances by one on each iteration, and `left = right - k + 1` is determined arithmetically rather than conditionally. The state transition consists of **incorporating the entering element and evicting the leaving element**, as illustrated by the running sum in [15.4](maximum-average-subarray.md). No inner contraction loop is required because the left endpoint follows directly from the window length.

## Variable-Size (Shrink-Until-Valid) Windows

In a variable-size window, `left` advances *conditionally* so that the window satisfies a domain invariant, and the objective is the *largest* or *smallest* valid window:

```
for right in 0..n-1:
    state.add(s[right])                        # expand
    while not valid(state):                    # invariant violated
        state.remove(s[left]); left++          # contract from the left
    answer = max(answer, right - left + 1)
```

**Monotonicity requirement:** Contraction must eventually restore validity (every sub-window of a valid window remains valid, or conversely every super-window of a valid window remains valid when minimizing length). If the predicate lacks monotonicity, this template cannot be applied directly. Problems [15.2](minimum-window-substring.md), [15.3](longest-repeating-character-replacement.md), [15.5](minimum-size-subarray-sum.md), and [15.7](max-consecutive-ones-iii.md) follow this structure.

## The Last-Index Map Technique

[Longest Substring Without Repeating Characters](longest-substring-without-repeating-characters.md) maintains a mapping from each character to its most recent index (`char -> last position`). When a duplicate character appears, `left` jumps *directly* past the previous occurrence (the same value-to-index state transition used in [10.2](../ch10-hash-tables/contains-duplicate-ii.md)). No inner `while` loop is required because the uniqueness invariant depends exclusively on the most recent sighting of the incoming character.

## The Monotonic Deque

[Sliding Window Maximum](sliding-window-maximum.md) requires querying the maximum element in the current window in $O(1)$ time per step. A double-ended queue stores **indices whose corresponding values are strictly decreasing**: the front holds the current maximum, indices that fall outside the window are evicted from the front, and elements smaller than or equal to the incoming value are evicted from the back before insertion. This structure generalizes the [monotonic stack](../ch08-stacks/index.md) by adding front-end expiration.

## Complexity Analysis

Let $n$ denote the length of the input array or string. Because `right` advances from $0$ to $n - 1$ once and `left` advances monotonically from $0$ to at most $n - 1$, each element enters the window once and leaves at most once, yielding at most $2n$ pointer moves and **$O(n)$ total time** even when an inner `while` loop is present. In algorithmic terms, every iteration of the inner `while` loop permanently evicts one element from the left boundary, so the total work of all inner iterations across the entire run cannot exceed $n$. Each state update executes in $O(1)$ time (an arithmetic update, a counter increment, or an amortized deque operation). Problems asking for a *contiguous subarray or substring* that maximizes or minimizes length under a monotone predicate therefore admit a linear-time sliding window instead of an $O(n^2)$ nested enumeration.
