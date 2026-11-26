# 11.0 Pattern Primer: The Local Choice, Defended

A **greedy** algorithm commits to the choice that appears best at the current step and never revisits earlier decisions. Although greedy algorithms are concise to implement, they are easy to misapply, because a locally optimal choice is safe only when the problem structure guarantees global optimality. In technical analysis and interviews, the central question is rarely what the greedy step is, but *why the greedy step is correct*.

<figure>
<img src="../figures/ch11_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea"><span class="label">Key idea</span> A greedy strategy is valid only when accompanied by a structural proof, typically either a staying-ahead invariant or an exchange argument. If a two-step counterexample exists in which a later choice invalidates an earlier greedy decision, dynamic programming is required instead.</div>

## The three core techniques

1. **Reach and frontier tracking:** Seen in [Jump Game](jump-game.md) (reachability) and [Jump Game II](jump-game-ii.md) (minimum steps). The algorithm maintains the *farthest reachable index* and extends it monotonically across a single pass. Correctness follows from a **staying-ahead argument**: if any optimal strategy reaches index `r` after `k` steps, the greedy strategy reaches at least `r` after `k` steps.

2. **Interval scheduling by sorting:** Seen in [Meeting Rooms](meeting-rooms.md) and [Meeting Rooms II](meeting-rooms-ii.md). Sorting intervals by start time (or finish time) reduces global overlap detection to adjacent comparisons: an interval overlaps *some* other interval if and only if it overlaps an immediate neighbor in sorted order. Processing in chronological order ensures every conflict is exposed at a sorted boundary.

3. **Deferred decisions with a heap:** Seen in [Minimum Number Of Refueling Stops](minimum-number-of-refueling-stops.md) and scheduling problems. Rather than committing when passing a candidate station, the algorithm records each eligible option in a **max-heap of previously bypassed choices** and extracts the largest value only when forced to replenish. This retroactive selection defers commitment until the exact point where a resource is required.

## Correctness proofs: the two standard forms

Most greedy correctness arguments reduce to one of two templates:

- **Exchange argument:** Any optimal solution can be transformed, step by step, into the greedy solution without degrading objective quality (for example, Task Scheduler and Meeting Rooms).
- **Staying ahead:** After each step, the partial state maintained by the greedy algorithm is at least as favorable as the partial state of any competing strategy (for example, the reachable frontier in Jump Game).

**Failure indicator:** Greedy selection fails when a later decision can invalidate an earlier commitment. Standard counterexamples include 0/1 knapsack (greedy by value-to-weight ratio fails), coin change with non-canonical denominations, and most dynamic programming problems. When any small counterexample breaks the local choice, the problem requires the state-space methods of [Chapter 2](../ch02-dynamic-programming/index.md).

## Complexity profile

Greedy algorithms almost always follow a **sort plus single pass** structure: $O(n \log n)$ for sorting (intervals, vehicles, stations), followed by $O(n)$ total scan work or $O(\log n)$ heap operations per step. Pure scan problems (such as reachability frontiers) run in $O(n)$ time. Because the implementation is short, the proof of optimality carries the primary analytical weight.
