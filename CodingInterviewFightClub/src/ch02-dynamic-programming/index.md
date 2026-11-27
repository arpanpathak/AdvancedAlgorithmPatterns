# Chapter 2: Dynamic Programming

<img class="plate" src="../art/ch02-plate.svg" alt="Chapter 02 cover plate">

> **Source:** `src/main/kotlin/dynamic_programming/`, `src/main/kotlin/array/dp/`, `src/main/kotlin/graph/dp/` (and friends)
>
> **Core principle:** Dynamic programming is organized recursion in which overlapping subproblems are computed once and reused across subsequent evaluations. Every formulation in this chapter follows four elements: **state, recurrence, base cases, and answer extraction**, where identifying the minimal sufficient state is the primary design step.
>
> **Prerequisites:** Recurrence analysis in [Reference §4](../reference/complexity.md).

## Problems at a Glance

| # | Problem | State and recurrence essence | Complexity | Page |
|---|---------|------------------------------|------------|------|
| 2.1 | Longest Common Substring | `dp[i][j]` = length of common substring *ending* at `(i,j)` | $O(mn)$ | [→](longest-common-substring.md) |
| 2.2 | Minimum Edit Distance | `dp[i][j]` = edit distance of prefixes; minimum of insert, delete, or replace | $O(mn)$ | [→](minimum-edit-distance.md) |
| 2.3 | Longest Common Subsequence | `dp[i][j]` = LCS of prefixes; match or skip | $O(mn)$ | [→](longest-common-subsequence.md) |
| 2.4 | 0/1 Knapsack | `dp[c]` = maximum value with capacity `c`; include or exclude | $O(nW)$ | [→](zero-one-knapsack.md) |
| 2.5 | Unbounded Knapsack | `dp[c]` = maximum value with capacity `c`; current item may be reused | $O(nW)$ | [→](unbounded-knapsack.md) |
| 2.6 | Partition Equal Subset Sum | subset-sum reachability; boolean `dp[s]` | $O(nS)$ | [→](partition-equal-subset-sum.md) |
| 2.7 | Maximum Product Subarray | track both maximum and minimum products to handle sign inversions | $O(n)$ | [→](maximum-product-subarray.md) |
| 2.8 | Frog Jump | set of reachable jump lengths per stone | $O(n^2)$ | [→](frog-jump.md) |
| 2.9 | Super Egg Drop | `dp[k][m]` = maximum floors testable with `k` eggs and `m` moves | $O(k \log f)$ | [→](super-egg-drop.md) |
| 2.10 | Minimum Cost To Cut A Stick | interval DP: `dp[i][j]` over sorted cut coordinates | $O(n^3)$ | [→](minimum-cost-to-cut-a-stick.md) |
| 2.11 | Minimum Cost To Merge Stones | interval DP with K-way pile grouping | $O(n^3)$ | [→](minimum-cost-to-merge-stones.md) |
| 2.12 | Closest Subsequence Sum | meet-in-the-middle (see [1.22](../ch01-binary-search/../ch12-backtracking/closest-subsequence-sum.md)) | $O(2^{n/2} \log 2^{n/2})$ | [→](../ch01-binary-search/../ch12-backtracking/closest-subsequence-sum.md) |
| 2.13 | Maximum Profit In Job Scheduling | sort by end time and compute `dp[i]` = maximum profit up to job `i` | $O(n \log n)$ | [→](maximum-profit-in-job-scheduling.md) |
| 2.14 | Count Ways To Pick K Coins Divisible By M | memoized state `(idx, k, rem)` | $O(nkm)$ | [→](count-ways-to-pick-k-coins-divisible-by-m.md) |
| 2.15 | Maximal Square | minimum-of-three grid recurrence | $O(mn)$ | [→](maximal-square.md) |
| 2.16 | Coin Change | unbounded-knapsack minimization | $O(AC)$ | [→](coin-change.md) |
| 2.17 | House Robber | include/exclude two-variable recurrence | $O(n)$ | [→](house-robber.md) |
| 2.18 | Maximum Subarray | Kadane maximum-ending-here recurrence | $O(n)$ | [→](maximum-subarray.md) |
| 2.19 | Longest Increasing Subsequence | recurrence over all preceding indices | $O(n^2)$ | [→](longest-increasing-subsequence.md) |
| 2.20 | Burst Balloons | interval DP with boundary sentinels | $O(n^3)$ | [→](burst-balloons.md) |
| 2.21 | Target Sum | `(index, sum)` memoization | $O(nS)$ | [→](target-sum.md) |
| 2.22 | Interleaving String | `(i, j)` prefix-matching memoization | $O(mn)$ | [→](interleaving-string.md) |
| 2.23 | Regular Expression Matching | `(i, j)` memoization with Kleene star `*` | $O(mn)$ | [→](regular-expression-matching.md) |
| 2.24 | Delete Operations For Two Strings | reduction from LCS to minimum deletions | $O(mn)$ | [→](delete-operations-for-two-strings.md) |
| 2.25 | Cherry Pickup | synchronized two-walker grid DP | $O(n^3)$ | [→](cherry-pickup.md) |
| 2.26 | Racecar | `(pos, speed)` state-space search | $O(win \cdot sp)$ | [→](racecar.md) |
| 2.27 | Min Taps To Water Garden | interval-covering greedy transition | $O(n)$ | [→](minimum-number-of-taps.md) |
| 2.28 | Shortest Common Supersequence | LCS table with path reconstruction | $O(mn)$ | [→](shortest-common-supersequence.md) |
| 2.29 | Min Cost Climbing Stairs | two-step linear recurrence | $O(n)$ | [→](min-cost-climbing-stairs.md) |
| 2.30 | Coin Change II | unbounded-knapsack combination count | $O(ca)$ | [→](coin-change-ii.md) |
| 2.31 | Unique Paths | grid DP and binomial counting | $O(mn)$ | [→](unique-paths.md) |
| 2.32 | Unique Paths II | obstacle-zeroed grid DP | $O(mn)$ | [→](unique-paths-ii.md) |
| 2.33 | Palindrome Partitioning II | palindrome table with minimum-cut DP | $O(n^2)$ | [→](palindrome-partitioning-ii.md) |
| 2.34 | Valid Palindrome III | reduction to longest palindromic subsequence | $O(n^2)$ | [→](valid-palindrome-iii.md) |
| 2.35 | Longest Palindromic Subsequence | interval memoization or LCS with reversed string | $O(n^2)$ | [→](longest-palindromic-subsequence.md) |
| 2.36 | Stone Game | relative-score interval DP | $O(n^2)$ | [→](stone-game.md) |
| 2.37 | Minimum Path Sum | grid minimization DP | $O(mn)$ | [→](minimum-path-sum.md) |
| 2.38 | Continuous Subarray Sum | prefix-sum modular congruence | $O(n)$ | [→](continuous-subarray-sum.md) |
| 2.39 | Number Of Zero-Filled Subarrays | contiguous run-length counting | $O(n)$ | [→](number-of-zero-filled-subarrays.md) |
| 2.40 | Subarray Product Less Than K | sliding-window product maintenance | $O(n)$ | [→](subarray-product-less-than-k.md) |
| 2.41 | String Chain | length-sorted predecessor DP | $O(nL^2)$ | [→](string-chain.md) |
| 2.42 | Partition Array Into Two Arrays | meet-in-the-middle partitioning | $O(2^{n/2} \log 2^{n/2})$ | [→](partition-array-into-two-arrays.md) |
| 2.43 | Minimum Increments to Form a Target Array | 1D DP / greedy difference accumulation | $O(1)$ | [→](minimum-increments-to-form-target-array.md) |

## Recommended Study Sequence

Sections 2.2 and 2.3 introduce the canonical two-dimensional prefix state `dp[i][j]`. Section 2.1 applies the same table geometry with a stricter contiguous recurrence. Sections 2.4 through 2.6 cover the knapsack family, followed by interval dynamic programming in Sections 2.10 and 2.11, and specialized state formulations in Sections 2.8, 2.9, and 2.13. Section 2.12 serves as a boundary case illustrating when the state space is too large for tabulation and meet-in-the-middle is required instead.
