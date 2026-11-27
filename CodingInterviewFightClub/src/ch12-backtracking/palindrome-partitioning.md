# 12.5 Palindrome Partitioning

> **Source:** [`src/main/kotlin/backtracking/PalindromePartitioning.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/PalindromePartitioning.kt)
> **Pattern:** prefix pruning · **Core page**

## The Problem

Given a string `s` of length `n` consisting of lowercase English letters, return **all possible palindrome partitions** of `s`. A partition splits `s` into one or more non-empty contiguous substrings whose concatenation equals `s`, and a palindrome partition requires every substring in the split to read the same forward and backward (every 1-character substring is a palindrome). Partitions may be returned in any order.

- Constraints: $1 \le n \le 16$; `s` consists of lowercase English letters.

## Examples

```
Input:  s = "aab"
Output: [["a", "a", "b"], ["aa", "b"]]
Explanation: Splitting "aab" into single characters yields ["a", "a", "b"], where every
             piece is a palindrome. Grouping the first two characters yields ["aa", "b"],
             where both "aa" and "b" are palindromes. Neither "ab" nor "aab" is a
             palindrome, so no other valid partition exists.
```

```
Input:  s = "a"
Output: [["a"]]
Explanation: A 1-character string has only one possible partition, ["a"], and "a" reads
             the same forward and backward.
```

<figure>
<img src="../figures/ch12_palindrome_partitioning.svg" alt="Palindrome Partitioning diagram"/>
</figure>

## Intuition: Choosing the Length of the Next Palindromic Piece

Trace `s = "aab"` from left to right starting at cursor `start = 0`. Trying a 1-character cut `end = 0` yields `"a"` (a palindrome), so the algorithm appends `"a"` to `path` and recurses to `start = 1`; cutting `"a"` at `end = 1` and `"b"` at `end = 2` reaches `start = 3` and records `["a", "a", "b"]`. Backtracking to `start = 1` and trying `end = 2` (`"ab"`) fails the palindrome check immediately, pruning that branch before any deeper call. Back at `start = 0`, `end = 1` (`"aa"`) passes, recurses to `start = 2` (`"b"`), and records `["aa", "b"]`, while `end = 2` (`"aab"`) is rejected at the root.

By contrast, for a string `s` of length $n$, an exhaustive baseline enumerates all $2^{n-1}$ subsets of cut positions between adjacent characters of `s`, slices the string into segments, and checks whether every segment is a palindrome. Whenever the very first prefix `s[0..end]` fails the palindrome check, that baseline still constructs all $2^{n - 1 - \text{end}}$ suffix segmentations before discarding the entire subtree.

The structural invariant that eliminates wasted suffix work is **local prefix decomposability**: a partition of the suffix `s[start..n - 1]` is valid if and only if its first piece `s[start..end]` (where `start <= end < n`) is a palindrome *and* the remaining suffix `s[end + 1..n - 1]` admits a valid palindrome partition. Because no global constraint couples distinct pieces, validating `isPalindrome(s, start, end)` before recursing to `dfs(end + 1, path)` guarantees that every leaf reached at `start == s.length` is automatically valid.

<div class="callout keyidea">
<span class="label">Key idea</span>

Validating `isPalindrome(s, start, end)` prior to descending turns the pruning filter into an inductive correctness proof: every substring appended to `path` is already verified, so reaching `start == s.length` requires zero post-validation at the leaves.

</div>

```
dfs(start, path):
    if start == len: record path (every char is consumed, all pieces were palindromes)
    for end in start..len-1:
        if s[start..end] is a palindrome:
            path.add(s[start..end])
            dfs(end + 1, path)      # the next piece starts right after this one
            path.removeLast()
```

For `s = "aab"`, the intermediate state progression shows how rejecting `"ab"` and `"aab"` prunes non-palindromic subtrees immediately:

| Call `dfs(start)` | Candidate `[start..end]` | Substring | Palindrome? | `path` After Choose | Next Action |
|-------------------|--------------------------|-----------|-------------|---------------------|-------------|
| `dfs(0)` | `[0..0]` | `"a"` | Yes | `["a"]` | recurse `dfs(1)` |
| `dfs(1)` | `[1..1]` | `"a"` | Yes | `["a", "a"]` | recurse `dfs(2)` |
| `dfs(2)` | `[2..2]` | `"b"` | Yes | `["a", "a", "b"]` | `dfs(3)` -> record `["a","a","b"]` |
| `dfs(1)` | `[1..2]` | `"ab"` | No | `["a"]` | pruned immediately |
| `dfs(0)` | `[0..1]` | `"aa"` | Yes | `["aa"]` | recurse `dfs(2)` -> record `["aa","b"]` |
| `dfs(0)` | `[0..2]` | `"aab"` | No | `[]` | pruned immediately |

Each candidate substring is verified by `isPalindrome(s, left, right)`, which advances two pointers inward in $O(\text{piece length})$ time. Under $n \le 16$, direct two-pointer verification incurs negligible overhead; for larger inputs, precomputing a 2D dynamic programming table `pal[i][j]` in $O(n^2)$ time reduces each palindrome test to $O(1)$.

## Approach 1: Enumerating All $2^{n-1}$ Partitions and Filtering

An exhaustive baseline enumerates all $2^{n-1}$ possible cut patterns of the string and checks whether every resulting substring is a palindrome. Although this method is correct, it constructs complete invalid partitions before discarding them, wasting work on prefixes that could have been rejected early.

## Approach 2: Palindrome-Pruned Backtracking (Optimal)

```kotlin
class PalindromePartitioning {
    /**
     * @param s input string
     * @return  all partitions of s into palindromic substrings
     */
    fun partition(s: String): List<List<String>> {
        val result = mutableListOf<List<String>>()

        fun isPalindrome(s: String, left: Int, right: Int): Boolean {
            var (l, r) = left to right
            while (l < r) {
                if (s[l++] != s[r--]) return false
            }
            return true
        }

        fun dfs(start: Int, path: MutableList<String>) {
            if (start == s.length) {                 // every character consumed: complete
                result.add(ArrayList(path))
                return
            }
            for (end in start until s.length) {
                if (isPalindrome(s, start, end)) {   // only extend with palindromic pieces
                    path.add(s.substring(start, end + 1))
                    dfs(end + 1, path)               // next piece starts after this one
                    path.removeAt(path.size - 1)     // undo
                }
            }
        }

        dfs(0, mutableListOf())
        return result
    }
}
```

```java
import java.util.*;

public class PalindromePartitioning {
    /**
     * @param s input string
     * @return  all partitions of s into palindromic substrings
     */
    public List<List<String>> partition(String s) {
        List<List<String>> result = new ArrayList<>();
        dfs(0, s, new ArrayList<>(), result);
        return result;
    }

    private void dfs(int start, String s, List<String> path, List<List<String>> result) {
        if (start == s.length()) {                   // every character consumed: complete
            result.add(new ArrayList<>(path));
            return;
        }

        for (int end = start; end < s.length(); end++) {
            if (isPalindrome(s, start, end)) {       // only extend with palindromic pieces
                path.add(s.substring(start, end + 1));
                dfs(end + 1, s, path, result);
                path.remove(path.size() - 1);        // undo
            }
        }
    }

    private boolean isPalindrome(String s, int l, int r) {
        while (l < r) {
            if (s.charAt(l++) != s.charAt(r--)) return false;
        }

        return true;
    }
}
```

```cpp
#include <string>
#include <vector>

class PalindromePartitioning {
    bool isPalindrome(const std::string& s, int l, int r) {
        while (l < r) {
            if (s[l++] != s[r--]) return false;
        }

        return true;
    }

    void dfs(int start, const std::string& s, std::vector<std::string>& path,
             std::vector<std::vector<std::string>>& result) {
        if (start == (int)s.size()) {                // every character consumed: complete
            result.push_back(path);
            return;
        }

        for (int end = start; end < (int)s.size(); end++) {
            if (isPalindrome(s, start, end)) {       // only extend with palindromic pieces
                path.push_back(s.substr(start, end - start + 1));
                dfs(end + 1, s, path, result);
                path.pop_back();                     // undo
            }
        }
    }

public:
    /**
     * @param s input string
     * @return  all partitions of s into palindromic substrings
     */
    std::vector<std::vector<std::string>> partition(std::string s) {
        std::vector<std::vector<std::string>> result;
        std::vector<std::string> path;
        dfs(0, s, path, result);
        return result;
    }
};
```

```python
def partition(s: str) -> list[list[str]]:
    """
    @param s: input string
    @return:  all partitions of s into palindromic substrings
    """
    result = []
    path = []

    def is_palindrome(l: int, r: int) -> bool:
        while l < r:
            if s[l] != s[r]:
                return False
            l += 1
            r -= 1

        return True

    def dfs(start: int) -> None:
        if start == len(s):                # every character consumed: complete
            result.append(path[:])
            return
        for end in range(start, len(s)):
            if is_palindrome(start, end):  # only extend with palindromic pieces
                path.append(s[start:end + 1])
                dfs(end + 1)               # next piece starts after this one
                path.pop()                 # undo

    dfs(0)
    return result
```

```rust
impl Solution {
    /// @param s input string
    /// @return  all partitions of s into palindromic substrings
    pub fn partition(s: String) -> Vec<Vec<String>> {
        let bytes = s.as_bytes();
        let mut result = Vec::new();
        let mut path = Vec::new();

        fn is_palindrome(bytes: &[u8], mut l: usize, mut r: usize) -> bool {
            while l < r {
                if bytes[l] != bytes[r] { return false; }
                l += 1; r -= 1;
            }

            true
        }

        fn dfs(start: usize, bytes: &[u8], path: &mut Vec<String>, result: &mut Vec<Vec<String>>) {
            if start == bytes.len() {            // every character consumed: complete
                result.push(path.clone());
                return;
            }

            for end in start..bytes.len() {
                if is_palindrome(bytes, start, end) {   // only extend with palindromic pieces
                    path.push(String::from_utf8(bytes[start..=end].to_vec()).unwrap());
                    dfs(end + 1, bytes, path, result);
                    path.pop();                  // undo
                }
            }
        }

        dfs(0, bytes, &mut path, &mut result);
        result
    }
}
```

## Dry run

**Input:** `s = "aab"`.

```
dfs(0):
  end=0: "a" is palindrome -> path=["a"].  dfs(1):
    end=1: "a" palindrome -> path=["a","a"].  dfs(2):
      end=2: "b" palindrome -> path=["a","a","b"].  dfs(3): start==len -> record ["a","a","b"].
      undo -> ["a","a"].
    undo -> ["a"].
    end=2: "ab" not palindrome -> skip.
  undo -> [].
  end=1: "aa" is palindrome -> path=["aa"].  dfs(2):
    end=2: "b" palindrome -> path=["aa","b"].  dfs(3): record ["aa","b"].
  undo.

result: [["a","a","b"],["aa","b"]] ✓
```

The pruning effect is visible at `end=2` during `dfs(1)`: the substring `"ab"` fails the palindrome check, so its entire subtree is never generated. The branching decision at each level selects the length of the next cut rather than individual characters.

## Complexity

Let $n$ denote the length of the input string `s`.

**Time.** In the worst case (such as a string of identical characters), there are $2^{n-1}$ valid partitions, each requiring $O(n)$ work to copy at the leaf and up to $O(n)$ work for palindrome checks:

$$
T(n) = O(n \cdot 2^n)
$$

This bound reflects up to $2^{n-1}$ root-to-leaf cut paths, each copying a partition whose substrings total length $n$.

**Space.** The call stack reaches depth $O(n)$, while storing all output partitions requires:

$$
S(n) = O(n \cdot 2^n)
$$

Excluding the returned output list, auxiliary memory for the recursion stack and active `path` list is $O(n)$.

## Variants and Follow-Ups

Several related problems share or adapt this cut-based partitioning structure. **Palindrome Partitioning II** ([`src/main/kotlin/string/dynamic_programming/PalindromePartitioning_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/dynamic_programming/PalindromePartitioning_II.kt)) asks for the *minimum* number of cuts rather than enumerating all partitions; because only an optimal scalar count is required, each cut becomes a state transition in dynamic programming instead of a backtracking branch. **Word Break II** ([`src/main/kotlin/string/backtracking/WordBreak_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/backtracking/WordBreak_II.kt)) uses the exact same skeleton of choosing the next substring length, replacing the palindrome test with dictionary membership. **Palindrome Partitioning III and IV** allow edits to form palindromes, introducing a dynamic programming cost per substring so that the filter checks whether the required edit count is at most $k$.

A common conceptual follow-up asks why no global validity check is required upon reaching a leaf. Unlike Sudoku, where cell assignments interact globally across rows, columns, and boxes, the validity of a palindrome partition is the conjunction of independent per-substring conditions. Because every substring is verified before it is appended to `path`, reaching `start == s.length` guarantees a valid complete partition; the pruning condition serves simultaneously as an optimization and as the inductive proof of correctness.
