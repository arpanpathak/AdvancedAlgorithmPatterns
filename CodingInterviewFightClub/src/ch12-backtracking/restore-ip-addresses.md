# 12.6 Restore IP Addresses

> **Source:** [`src/main/kotlin/backtracking/RestoreIPAddresses.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/RestoreIPAddresses.kt)
> **Pattern:** segment-length pruning · **Core page**

## The Problem

Given a string `s` consisting exclusively of digits, return all possible valid IPv4 addresses obtainable by inserting three `'.'` characters. Each of the four segments must represent an integer in the range `0..255` with no leading zeros (except for the single-digit segment `"0"` itself).

- Constraints: $1 \le n \le 20$; digits only.

## Examples

```
Input:  s = "25525511135"
Output: ["255.255.11.135", "255.255.111.35"]
Explanation: All 11 digits must be partitioned into 4 octets in 0..255 with no leading
             zeros. Because each octet has at most 3 digits, the first two octets must
             be "255" and "255", leaving "11135", which splits into "11"."135" or
             "111"."35".
```

```
Input:  s = "0000"
Output: ["0.0.0.0"]
Explanation: With 4 digits, each of the 4 octets must have length 1, yielding "0.0.0.0".
             A standalone "0" is permitted; only multi-digit segments starting with '0'
             are invalid.
```

```
Input:  s = "101023"
Output: ["1.0.10.23", "1.0.102.3", "10.1.0.23", "10.10.2.3", "101.0.2.3"]
Explanation: Five 3-dot splits keep every octet within 0..255 without leading zeros.
             Splits such as "1.01.02.3" or "10.1.02.3" are rejected because "01" and
             "02" contain leading zeros.
```

<figure>
<img src="../figures/ch12_restore_ip_addresses.svg" alt="Restore IP Addresses diagram"/>
</figure>

## Intuition: Four Fixed Segments with Bounded Lengths

Trace `s = "101023"` starting at index `i = 0` with an empty `path`. The first octet may consume 1, 2, or 3 digits (`"1"`, `"10"`, or `"101"`), all within `0..255`. Taking `"1"` advances `i` to `1`, where `"0"` is valid, while `"01"` and `"010"` are rejected immediately because multi-digit octets cannot start with `'0'`. Continuing with `"10"` (`i = 2..4`) and `"23"` (`i = 4..6`) reaches `path.size == 4` with `i == 6` and records `"1.0.10.23"`, whereas choosing `"2"` at `i = 4` hits `path.size == 4` with `"3"` still unconsumed (`i = 5 < 6`) and prunes immediately.

By contrast, treating IPv4 restoration as an unconstrained 3-cut partitioning problem over a string of length $n$ examines $\binom{n - 1}{3}$ dot placements and validates segments afterward, wasting work on multi-digit segments greater than 255 or strings whose total length exceeds 12 characters (no valid IPv4 address can exceed $4 \times 3 = 12$ digits).

The structural invariant imposed by the IPv4 grammar is a **constant-shape search tree**: every valid address has depth exactly $4$ (four octets) and branching factor at most $3$ (octet length `len in 1..3`), because any four-digit substring is either $\ge 1000$ or contains a leading zero. At each position `i`, every candidate `segment = s[i..i + len)` must also satisfy two local predicates:
- **No leading zeros:** `segment.length == 1 || segment[0] != '0'`.
- **8-bit range:** `segment.toInt() <= 255`.

In the algorithm, the loop `for (len in 1..3)` combined with the depth guard `if (path.size == 4)` enforces this bounded tree directly, pruning invalid octets before recursing to `dfs(i + len, path)`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Bounding recursion depth to 4 segments and branching factor to `len in 1..3` caps the entire search tree at $3^4 = 81$ leaves regardless of input length. Any branch that reaches `path.size == 4` with `i < s.length` cannot consume the remaining digits and terminates immediately.

</div>

```
dfs(i, path):                 # i = position in s, path = segments so far
    if path.size == 4:
        if i == len: record (all digits consumed, exactly 4 segments)
        return                # 4 segments reached but digits remain -> invalid, prune
    for len in 1..3:
        if i + len <= len(s):
            segment = s[i..i+len)
            if segment is valid (no leading zero, value <= 255):
                path.add(segment); dfs(i + len, path); path.removeLast()
```

For `s = "101023"`, the table below shows how the leading-zero guard and four-segment cap prune invalid splits before reaching depth 4:

| Depth (`path.size`) | Index `i` | Candidate `segment` | Valid? | Reason / State Transition |
|---------------------|-----------|---------------------|--------|---------------------------|
| `0` | `0` | `"1"` | Yes | `path = ["1"]`, recurse `i = 1` |
| `1` | `1` | `"0"` | Yes | `path = ["1", "0"]`, recurse `i = 2` |
| `1` | `1` | `"01"` | No | Leading zero (`len > 1 && s[1] == '0'`) -> pruned |
| `2` | `2` | `"10"` | Yes | `path = ["1", "0", "10"]`, recurse `i = 4` |
| `3` | `4` | `"23"` | Yes | `path.size == 4 && i == 6` -> record `"1.0.10.23"` |
| `3` | `4` | `"2"` | Yes | `path.size == 4 && i == 5 < 6` -> leftover `"3"`, pruned |

<div class="callout warn">
<span class="label">Boundary trap</span>

Single-digit `"0"` is a valid IPv4 octet (for example, `"0.0.0.0"`), whereas multi-digit `"00"` or `"01"` is invalid. Writing `segment[0] == '0'` without the `segment.length > 1` guard erroneously rejects all addresses containing zero octets.

</div>

## Approach 1: Four Nested Loops

Iterating over every valid triple of cut positions using nested loops validates all candidate segmentations directly. This approach is an unrolled form of the same search, though it introduces additional boundary checks compared to recursive backtracking.

## Approach 2: Backtracking with Segment Pruning (Optimal)

```kotlin
class RestoreIPAddresses {
    /**
     * @param s digit string
     * @return  all valid IP addresses obtainable by inserting dots
     */
    fun restoreIpAddresses(s: String): List<String> {
        val result = mutableListOf<String>()

        fun dfs(i: Int, path: MutableList<String>) {
            if (path.size == 4) {                        // four segments placed
                if (i == s.length) {                     // ...and all digits used: complete
                    result.add(path.joinToString("."))
                }
                return                                   // 4 segments but digits remain: prune
            }

            for (len in 1..3) {                          // segments are 1-3 digits
                if (i + len <= s.length) {
                    val segment = s.substring(i, i + len)

                    // Skip invalid segments
                    if ((segment.length > 1 && segment[0] == '0') || segment.toInt() > 255) continue

                    path.add(segment)
                    dfs(i + len, path)
                    path.removeAt(path.size - 1)         // undo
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

public class RestoreIPAddresses {
    /**
     * @param s digit string
     * @return  all valid IP addresses obtainable by inserting dots
     */
    public List<String> restoreIpAddresses(String s) {
        List<String> result = new ArrayList<>();
        dfs(0, s, new ArrayList<>(), result);
        return result;
    }

    private void dfs(int i, String s, List<String> path, List<String> result) {
        if (path.size() == 4) {                          // four segments placed
            if (i == s.length()) {                       // ...and all digits used: complete
                result.add(String.join(".", path));
            }

            return;                                      // 4 segments but digits remain: prune
        }

        for (int len = 1; len <= 3; len++) {
            if (i + len > s.length()) continue;
            String seg = s.substring(i, i + len);

            if ((seg.length() > 1 && seg.charAt(0) == '0')      // leading zero
                || Integer.parseInt(seg) > 255) continue;       // out of range

            path.add(seg);
            dfs(i + len, s, path, result);
            path.remove(path.size() - 1);                // undo
        }
    }
}
```

```cpp
#include <string>
#include <vector>

class RestoreIPAddresses {
    void dfs(int i, const std::string& s, std::vector<std::string>& path,
             std::vector<std::string>& result) {
        if (path.size() == 4) {                          // four segments placed
            if (i == (int)s.size()) {                    // ...and all digits used: complete
                result.push_back(path[0] + "." + path[1] + "." + path[2] + "." + path[3]);
            }

            return;                                      // 4 segments but digits remain: prune
        }

        for (int len = 1; len <= 3; len++) {
            if (i + len > (int)s.size()) continue;
            std::string seg = s.substr(i, len);

            if ((seg.size() > 1 && seg[0] == '0') || std::stoi(seg) > 255) continue;

            path.push_back(seg);
            dfs(i + len, s, path, result);
            path.pop_back();                             // undo
        }
    }

public:
    /**
     * @param s digit string
     * @return  all valid IP addresses obtainable by inserting dots
     */
    std::vector<std::string> restoreIpAddresses(std::string s) {
        std::vector<std::string> result;
        std::vector<std::string> path;
        dfs(0, s, path, result);
        return result;
    }
};
```

```python
def restore_ip_addresses(s: str) -> list[str]:
    """
    @param s: digit string
    @return:  all valid IP addresses obtainable by inserting dots
    """
    result = []
    path = []

    def dfs(i: int) -> None:
        if len(path) == 4:                   # four segments placed
            if i == len(s):                  # ...and all digits used: complete
                result.append(".".join(path))

            return                           # 4 segments but digits remain: prune

        for length in range(1, 4):           # segments are 1-3 digits
            if i + length <= len(s):
                seg = s[i:i + length]
                if (len(seg) > 1 and seg[0] == "0") or int(seg) > 255:
                    continue                 # leading zero or out of range
                path.append(seg)
                dfs(i + length)
                path.pop()                   # undo

    dfs(0)
    return result
```

```rust
impl Solution {
    /// @param s digit string
    /// @return  all valid IP addresses obtainable by inserting dots
    pub fn restore_ip_addresses(s: String) -> Vec<String> {
        let mut result = Vec::new();
        let mut path: Vec<&str> = Vec::new();

        fn dfs<'a>(i: usize, s: &'a str, path: &mut Vec<&'a str>, result: &mut Vec<String>) {
            if path.len() == 4 {                     // four segments placed
                if i == s.len() {                    // ...and all digits used: complete
                    result.push(path.join("."));
                }

                return;                              // 4 segments but digits remain: prune
            }

            for len in 1..=3 {
                if i + len > s.len() { continue; }
                let seg = &s[i..i + len];
                if (seg.len() > 1 && seg.starts_with('0')) || seg.parse::<i32>().unwrap() > 255 {
                    continue;                        // leading zero or out of range
                }
                path.push(seg);
                dfs(i + len, s, path, result);
                path.pop();                          // undo
            }
        }

        dfs(0, &s, &mut path, &mut result);
        result
    }
}
```

## Dry run

**Input:** `s = "25525511135"`.

```
dfs(0): segments possible: "2","25","255"
  "2" -> path=["2"].  dfs(1):
    "5","55","552"?  "552" > 255 skip.  "5" -> path=["2","5"].  dfs(2):
      "5","52","525"? skip.  "5" -> path=["2","5","5"].  dfs(3): path.size==4? no (3).  ...
      "52" -> path=["2","5","52"].  dfs(4):
        need 1 more segment from "51135": "5" -> path=[..,"5"] -> dfs: 4 segments, digits remain -> prune.
        "51" -> path=[..,"51"] -> digits remain -> prune.  "511" > 255 skip.
      ... no way to finish with 4 segments -> dead end
  "25" -> path=["25"].  dfs(2):
    "5" -> path=["25","5"].  dfs(3):
      "5" -> path=["25","5","5"].  dfs(4):
        "5","51","511" -> "5": path=["25","5","5","5"]: 4 segments, i=5 < len -> prune.
        "51": path=["25","5","5","51"]: prune.  "511" > 255 skip.
        -> dead end
      "52" -> path=["25","5","52"].  dfs(5):
        remaining "51135": "5" -> 4 segs, digits remain -> prune.  "51" -> prune. "511" skip.
        -> dead end
    "52" -> path=["25","52"].  dfs(4):
      "5" -> path=["25","52","5"].  dfs(5):
        "5" -> path=["25","52","5","5"] -> prune (digits remain: "135")
        "51" -> prune.  "511" skip.  dead end
      "52" -> path=["25","52","52"].  dfs(6):
        "5" -> prune.  "51" -> prune.  "511" skip.  dead end
    "525" skip (>255)
  "255" -> path=["255"].  dfs(3):
    "2" -> path=["255","2"].  dfs(4):
      "5" -> path=["255","2","5"].  dfs(5):
        "1" -> path=["255","2","5","1"].  4 segments, i=6 < 11 -> prune
        "11" -> path=["255","2","5","11"]. prune.  "111" -> prune.
        dead end
      "55" -> path=["255","2","55"].  dfs(6):
        "1" -> prune.  "11" -> prune.  "111" -> prune.  dead end
    "25" -> path=["255","25"].  dfs(5):
      "5" -> path=["255","25","5"].  dfs(6):
        "1" -> path=[..,"1"] -> 4 segs, i=7 < 11 -> prune.
        "11" -> prune.  "111" -> prune.  dead end
      "51" -> path=["255","25","51"].  dfs(7):
        "1" -> prune.  "13" -> prune.  "135" -> prune.  dead end
      "511" > 255 skip
    "255" -> path=["255","255"].  dfs(6):
      "1" -> path=["255","255","1"].  dfs(7):
        "1" -> path=[..,"1"] -> prune.  "13" -> prune.  "135" -> prune.  dead end
      "11" -> path=["255","255","11"].  dfs(8):
        "1" -> path=["255","255","11","1"] -> 4 segs, i=9 < 11 -> prune
        "13" -> path=[..,"13"] -> prune.  "135" -> prune.  dead end
      "111" -> path=["255","255","111"].  dfs(9):
        "3" -> path=["255","255","111","3"] -> 4 segs, i=10 < 11 -> prune
        "35" -> prune.  dead end
    "2551" > 255 skip

result: ["255.255.11.135","255.255.111.35"] ✓
```

This abridged trace illustrates the pruning behavior: branches that accumulate four segments while digits remain terminate immediately, and every out-of-range or leading-zero segment is rejected before recursing. Because the grammar is tightly constrained, the explored tree remains small.

## Complexity

Let $n$ denote the length of the input string `s`.

**Time.** The recursion tree has depth at most 4 and branching factor at most 3, yielding at most $3^4 = 81$ leaf states regardless of input length:

$$
T(n) = O(1) \quad \text{(constant, as the shape is fixed)}
$$

Physically, the algorithm explores at most 81 fixed-depth paths, each performing constant-time 1-to-3-digit substring checks and joining four short segments at valid leaves.

**Space.** Both the recursion path (at most 4 segments) and the output size are bounded by a constant:

$$
S(n) = O(1) \text{ extra}
$$

The call stack never exceeds depth 4, and `path` holds at most four strings of length 1 to 3.

## Variants and Follow-Ups

This segmentation pattern relates closely to several string-parsing problems. **Validate IP Address** ([9.7](../ch09-strings/validate-ip-address.md)) addresses the verification direction of the same grammar: whereas that problem validates an existing address, this problem generates all valid addresses from a raw digit string. **Decode Ways** and related expression-restoration problems apply the same skeleton of choosing a bounded next-piece length, validating it, and recursing under different validity predicates. **Expression Add Operators** ([`src/main/kotlin/backtracking/ExpressionAndAddOperators.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/ExpressionAndAddOperators.kt)) extends this cut-based backtracking framework with arithmetic evaluation state, tracking both the running total and the previous operand to preserve multiplication precedence.

The efficiency of this algorithm stems directly from the four-segment cap combined with the 1-to-3 digit length bound. Because the IPv4 format fixes the exact number of segments, any branch that reaches four segments without consuming the entire string has no valid continuation and terminates immediately, reducing the search space from $2^{n-1}$ arbitrary cuts to at most $3^4$ bounded nodes.
