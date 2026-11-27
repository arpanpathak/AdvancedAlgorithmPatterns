# Chapter 15: Sliding Window

<img class="plate" src="../art/ch15-plate.svg" alt="Chapter 15 cover plate">

> **Source:** `src/main/kotlin/sliding_window/`
>
> **Core principle:** A sliding window defines a *contiguous subarray or substring view* that advances one position at a time. Rather than recomputing the objective over every subarray in $O(n^2)$ time, the algorithm updates the window state *incrementally* as its two endpoints advance, achieving $O(n)$ time. Two primary forms arise: **fixed-size** windows (where the length remains constant at $k$) and **variable-size** windows (where the boundaries expand and contract to maintain a validity invariant).
>
> **Prerequisites:** Two-pointer traversal from [Chapter 3](../ch03-arrays/index.md), hash tables from [Chapter 10](../ch10-hash-tables/index.md) for maintaining character frequencies, and the double-ended queue (deque) from [Chapter 8](../ch08-stacks/index.md) for the sliding-window maximum variant.

## Core Problem Set

| # | Problem | Pattern | Complexity | Page |
|---|---------|---------|------------|------|
| 15.1 | Longest Substring Without Repeating Characters | last-index map | $O(n)$ | [→](longest-substring-without-repeating-characters.md) |
| 15.2 | Minimum Window Substring | two maps + formed-count | $O(n)$ | [→](minimum-window-substring.md) |
| 15.3 | Longest Repeating Character Replacement | max-count window | $O(n)$ | [→](longest-repeating-character-replacement.md) |
| 15.4 | Maximum Average Subarray I | fixed-size running sum | $O(n)$ | [→](maximum-average-subarray.md) |
| 15.5 | Minimum Size Subarray Sum | shrink-until-valid | $O(n)$ | [→](minimum-size-subarray-sum.md) |
| 15.6 | Sliding Window Maximum | monotonic deque | $O(n)$ | [→](sliding-window-maximum.md) |
| 15.7 | Max Consecutive Ones III | flip-budget window | $O(n)$ | [→](max-consecutive-ones-iii.md) |
| 15.8 | Permutation In String | fixed-size anagram window | $O(n)$ | [→](permutation-in-string.md) |
| 15.9 | Maximum Erasure Value | all-unique window + sum | $O(n)$ | [→](maximum-erasure-value.md) |
| 15.10 | Longest Subarray Of 1s After Deleting One | zero-count window | $O(n)$ | [→](longest-subarray-of-ones-after-deleting-one.md) |
| 15.11 | Find All Anagrams | fixed-window frequency | $O(n)$ | [→](find-all-anagrams.md) |
| 15.12 | Max Vowels In Substring | fixed-window counter | $O(n)$ | [→](maximum-number-of-vowels-in-a-substring.md) |
| 15.13 | Minimum Window Subsequence | forward-backward sweep | $O(nm)$ | [→](minimum-window-subsequence.md) |
| 15.14 | Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit | variable sliding window with dual monotonic deques | $O(n)$ | [→](longest-continuous-subarray-with-abs-diff-limit.md) |
| 15.15 | Maximum Sum of Distinct Subarrays With Length K | sliding window with hash set uniqueness guard | $O(1)$ | [→](maximum-sum-of-distinct-subarrays-with-length-k.md) |
| 15.16 | Minimum Swaps to Group All 1's Together | fixed-size sliding window | $O(1)$ | [→](minimum-swaps-to-group-all-ones-together.md) |
| 15.17 | Programmer String (Non-Programmer Section Length) | greedy non-overlapping minimum-window extraction | $O(M) = O(1)$ | [→](programmer-string.md) |

## Additional Implementations in `sliding_window/`

The directory [`src/main/kotlin/sliding_window/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/sliding_window/) also contains implementations for Maximum Erasure Value, Maximum Sum Of Distinct Subarrays With Length K, Longest Continuous Subarray With Absolute Difference ≤ Limit, Longest Subarrays Of Ones After Deleting One Element, Minimum Swaps To Group All Ones Together, Partition Labels, and Programmer String. The companion `string/sliding_window/` subdirectory holds the string-focused variants.

Additional problem pages are appended to the summary table above as they are completed.
