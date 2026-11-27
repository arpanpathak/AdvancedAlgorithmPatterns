# 14.1 Merge Sort

> **Source:** [`src/main/kotlin/sorting/MergeSort.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sorting/MergeSort.kt)
> **Pattern:** divide and merge · **Core page**

## The Problem

Given an integer array `arr` of length `n`, sort its elements in **non-decreasing (ascending) order** using the divide-and-conquer **merge sort** algorithm. When sorting records with equal keys, a **stable** merge sort preserves the original left-to-right relative order of equal elements.

- Constraints: $0 \le n \le 10^5$; elements fit in 32-bit signed integers; guaranteed $O(n \log n)$ worst-case time complexity and $O(n)$ auxiliary space.

## Examples

```
Input:  arr = [38, 27, 43, 3, 9, 82, 10]
Output: [3, 9, 10, 27, 38, 43, 82]
Explanation: Splitting at mid = 3 produces left half [38, 27, 43] and right half [3, 9, 82, 10].
             Recursively sorting each half yields L = [27, 38, 43] and R = [3, 9, 10, 82].
             A linear two-pointer merge repeatedly takes the smaller front element from L or R,
             producing [3, 9, 10, 27, 38, 43, 82].
```

```
Input:  arr = [4, -2, 4, 0, -2]
Output: [-2, -2, 0, 4, 4]
Explanation: Splitting into [4, -2] and [4, 0, -2] recursively sorts the halves into
             L = [-2, 4] and R = [-2, 0, 4]. Merging takes -2 from L before -2 from R
             (when breaking ties with <= for stability), then 0, then both 4s, yielding
             [-2, -2, 0, 4, 4].
```

<figure>
<img src="../figures/ch14_merge_sort.svg" alt="Merge Sort diagram"/>
</figure>

## Intuition: Divide Into Halves and Merge Sorted Sequences

Consider sorting `[38, 27, 43, 3, 9, 82, 10]`. Suppose the left half and right half have already been sorted into two neat decks: `L = [27, 38, 43]` and `R = [3, 9, 10, 82]`. Looking only at the two front cards (`27` and `3`), `3 < 27` immediately proves that `3` is smaller than *every* remaining card in `L` (`27`, `38`, and `43`). A single comparison therefore leaps `3` past three elements at once, rather than nudging it left one neighbor at a time.

Formally, let $n$ denote the array length, and define an **inversion** as any out-of-order index pair $(a, b)$ with $a < b$ and `arr[a] > arr[b]`. Quadratic sorting algorithms such as bubble sort and insertion sort resolve at most one inversion per adjacent swap. Because an array of length $n$ can contain up to $\binom{n}{2} = \Theta(n^2)$ inversions, any algorithm that moves elements by only one position per comparison is bounded below by $\Omega(n^2)$ work in the worst case. Physically, eliminating only adjacent inversions forces a small value near the right end (such as `3`) to pay for a separate swap across every larger element to its left.

Merge sort breaks this quadratic barrier by **eliminating inversions across long distances in bulk** through divide-and-conquer:

1. **Divide:** Split the array of length $n$ at `mid = n / 2` into two halves of sizes $\lfloor n/2 \rfloor$ and $\lceil n/2 \rceil$.
2. **Conquer:** Recursively sort the left half `L` and the right half `R` until reaching base subarrays of length $0$ or $1$, which are vacuously sorted.
3. **Merge:** Combine the two sorted halves into a single sorted sequence using a two-pointer scan (`i` indexing `L`, `j` indexing `R`, and `k` writing into `A`).

<div class="callout keyidea">
<span class="label">Key idea</span>

Once `L` and `R` are individually sorted, the globally smallest remaining element must sit at either `L[i]` or `R[j]`. Each comparison therefore places one element into its final position in the merged segment in $O(1)$ time, yielding $O(n)$ merge work per recursion level across $\lceil \log_2 n \rceil$ balanced levels for a guaranteed $\Theta(n \log n)$ bound.

</div>

<figure>
<img src="../figures/ch14_merge_sort_trace.svg" alt="Merge Sort Two-Pointer Merge and Per-Level Work Invariant"/>
</figure>

For the top-level merge of `L = [27, 38, 43]` and `R = [3, 9, 10, 82]`, the two pointers advance monotonically across the sorted fronts:

| Step | `i` (`L[i]`) | `j` (`R[j]`) | Comparison | Written to `A[k]` | Output Prefix `A[0..k]` |
|------|--------------|--------------|------------|-------------------|-------------------------|
| `1` | `0` (`27`) | `0` (`3`) | `3 < 27` | `R[0] = 3` | `[3]` |
| `2` | `0` (`27`) | `1` (`9`) | `9 < 27` | `R[1] = 9` | `[3, 9]` |
| `3` | `0` (`27`) | `2` (`10`) | `10 < 27` | `R[2] = 10` | `[3, 9, 10]` |
| `4` | `0` (`27`) | `3` (`82`) | `27 <= 82` | `L[0] = 27` | `[3, 9, 10, 27]` |
| `5` | `1` (`38`) | `3` (`82`) | `38 <= 82` | `L[1] = 38` | `[3, 9, 10, 27, 38]` |
| `6` | `2` (`43`) | `3` (`82`) | `43 <= 82` | `L[2] = 43` | `[3, 9, 10, 27, 38, 43]` |
| `7` | `3` (done) | `3` (`82`) | drain `R` | `R[3] = 82` | `[3, 9, 10, 27, 38, 43, 82]` |

<div class="callout warn">
<span class="label">Stability boundary</span>

Stability requires breaking ties in favor of the left half (`L[i] <= R[j]`). Using strict `<` (as in the raw Kotlin snippet below) still produces a correctly sorted integer array, but reverses the relative order of equal keys when sorting structured records.

</div>

**Space trade-off and generalizations.** Allocating temporary halves `L` and `R` requires $O(n)$ auxiliary space (or $O(n)$ total when backed by a single reusable scratch buffer), trading linear memory for guaranteed $\Theta(n \log n)$ worst-case time and stability. The same merge invariant powers inversion counting (accumulating `leftCount - i` whenever `R[j] < L[i]`), $k$-way merging in [4.3](../ch04-linked-lists/merge-two-sorted-lists.md), and external disk-based sorting.

## Approach 1: Quadratic Comparison Sorts ($O(n^2)$)

Bubble sort and insertion sort require $O(n^2)$ comparisons in the worst case. While practical for very small arrays, they do not scale to large inputs and serve primarily as a baseline motivating $O(n \log n)$ divide-and-conquer algorithms.

## Approach 2: Recursive Merge Sort (Optimal)

```kotlin
class MergeSort {
    /**
     * Merge two sorted halves L and R into A
     * @param A          destination array
     * @param L          sorted left half
     * @param leftCount  size of L
     * @param R          sorted right half
     * @param rightCount size of R
     */
    fun merge(A: IntArray, L: IntArray, leftCount: Int, R: IntArray, rightCount: Int) {
        var (i, j, k) = listOf(0, 0, 0)

        while (i < leftCount && j < rightCount) {      // two-pointer compare-and-advance
            if (L[i] < R[j]) A[k++] = L[i++]
            else A[k++] = R[j++]
        }
        while (i < leftCount) A[k++] = L[i++]          // leftover from L
        while (j < rightCount) A[k++] = R[j++]         // leftover from R
    }

    /**
     * @param arr array to sort (in place, via the merged halves)
     * @param n   size of the segment being sorted
     */
    fun merge_sort(arr: IntArray, n: Int) {
        if (n < 2) return                              // base case: 0/1 elements sorted
        val mid = n / 2

        val L = IntArray(mid) { arr[it] }              // copy left half
        val R = IntArray(n - mid) { arr[it + mid] }    // copy right half

        merge_sort(L, mid)                             // sort left
        merge_sort(R, n - mid)                         // sort right
        merge(arr, L, mid, R, n - mid)                 // merge back
    }
}
```

```java
public class MergeSort {
    /** @param arr array to sort @param n segment size */
    public void mergeSort(int[] arr, int n) {
        if (n < 2) return;                             // base case
        int mid = n / 2;
        int[] L = new int[mid];
        int[] R = new int[n - mid];
        System.arraycopy(arr, 0, L, 0, mid);           // copy left half
        System.arraycopy(arr, mid, R, 0, n - mid);     // copy right half

        mergeSort(L, mid);                             // sort left
        mergeSort(R, n - mid);                         // sort right
        merge(arr, L, mid, R, n - mid);                // merge back
    }

    /** Merge two sorted halves into arr */
    private void merge(int[] arr, int[] L, int left, int[] R, int right) {
        int i = 0, j = 0, k = 0;

        while (i < left && j < right) arr[k++] = (L[i] <= R[j]) ? L[i++] : R[j++];
        while (i < left) arr[k++] = L[i++];
        while (j < right) arr[k++] = R[j++];
    }
}
```

```cpp
#include <vector>

class MergeSort {
    void merge(std::vector<int>& arr, std::vector<int>& L,
               std::vector<int>& R) {
        int i = 0, j = 0, k = 0;

        while (i < (int)L.size() && j < (int)R.size()) arr[k++] = (L[i] <= R[j]) ? L[i++] : R[j++];
        while (i < (int)L.size()) arr[k++] = L[i++];
        while (j < (int)R.size()) arr[k++] = R[j++];
    }

public:
    /** @param arr array to sort */
    void mergeSort(std::vector<int>& arr) {
        int n = arr.size();
        if (n < 2) return;                             // base case
        int mid = n / 2;

        std::vector<int> L(arr.begin(), arr.begin() + mid);   // copy left half
        std::vector<int> R(arr.begin() + mid, arr.end());     // copy right half

        mergeSort(L);                                  // sort left
        mergeSort(R);                                  // sort right
        merge(arr, L, R);                              // merge back
    }
};
```

```python
def merge_sort(arr: list[int]) -> list[int]:
    """
    @param arr: array to sort
    @return:    sorted array (new list; the recursive flavor)
    """
    if len(arr) < 2:
        return arr
    mid = len(arr) // 2

    left = merge_sort(arr[:mid])       # sort left half
    right = merge_sort(arr[mid:])      # sort right half

    merged = []
    i = j = 0

    while i < len(left) and j < len(right):      # two-pointer compare-and-advance
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged
```

```rust
impl Solution {
    /// @param arr array to sort
    /// @return    sorted array
    pub fn merge_sort(arr: Vec<i32>) -> Vec<i32> {
        fn merge(a: &[i32], b: &[i32]) -> Vec<i32> {
            let mut out = Vec::with_capacity(a.len() + b.len());
            let (mut i, mut j) = (0, 0);

            while i < a.len() && j < b.len() {
                if a[i] <= b[j] { out.push(a[i]); i += 1; } else { out.push(b[j]); j += 1; }
            }
            out.extend_from_slice(&a[i..]);
            out.extend_from_slice(&b[j..]);
            out
        }

        if arr.len() < 2 { return arr; }
        let mid = arr.len() / 2;
        merge(&Self::merge_sort(arr[..mid].to_vec()), &Self::merge_sort(arr[mid..].to_vec()))
    }
}
```

## Dry Run

**Input:** `[38, 27, 43, 3, 9, 82, 10]`.

```
merge_sort([38,27,43,3,9,82,10])   n=7, mid=3
  L=[38,27,43], R=[3,9,82,10]
  merge_sort(L): L=[38,27,43] -> mid=1 -> L2=[38], R2=[27,43]
    merge_sort([27,43]) -> [27,43]
    merge([38],[27,43]): 27 < 38 -> [27, 38, 43]
  merge_sort(R): R=[3,9,82,10] -> [3, 9, 10, 82]
  merge([27,38,43],[3,9,10,82]):
    3,9,10 < 27 -> [3,9,10]; then 27,38,43,82 -> [3,9,10,27,38,43,82] ✓
```

At the top-level merge, three elements from `R` (`3, 9, 10`) are copied before any element of `L`, illustrating the independent two-pointer scan across sorted fronts, analogous to the linked-list merge in [4.3](../ch04-linked-lists/merge-two-sorted-lists.md).

## Complexity

**Time.** Let $n$ be the number of elements in the array. Splitting the segment into two halves of size $n / 2$ and merging them in a single linear pass yields the recurrence $T(n) = 2T(n / 2) + O(n)$, which expands to $\lceil \log_2 n \rceil$ recursion levels with $O(n)$ merge work per level:

$$
T(n) = O(n \log n) \quad \text{(worst, average, and best cases are identical)}
$$

In the algorithm, every level of the recursion tree copies and merges all $n$ elements exactly once across its disjoint subarrays, and the halving split guarantees the tree never exceeds $\lceil \log_2 n \rceil$ levels regardless of input order.

**Space.** Allocating temporary left and right halves requires $O(n)$ auxiliary buffer space (plus $O(\log n)$ recursion stack depth):

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Count Inversions:** Augment the merge comparison to accumulate `leftCount - i` whenever `R[j] < L[i]`, counting all inversions in $O(n \log n)$ time.
- **Merge K Sorted Lists** ([4.3](../ch04-linked-lists/index.md)): Apply divide-and-conquer pairwise merging across $k$ sorted sequences, or maintain a min-heap of size $k$.
- **Stability of Merge Sort vs. Quicksort:** Merge sort is stable when the merge condition uses `<=` (selecting from the left half on equal keys), preserving the relative order of equal elements. In-place quicksort swaps elements across long distances during partitioning, which can invert the relative order of equal keys. Stability is essential when sorting records by a secondary key followed by a primary key.
