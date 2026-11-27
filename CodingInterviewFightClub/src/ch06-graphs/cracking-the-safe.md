# 6.29 Cracking The Safe

> **Source**: [`src/main/kotlin/graph/euler/circuit/CrackingTheSafe.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/euler/circuit/CrackingTheSafe.kt)
> **Pattern**: Eulerian circuit (de Bruijn) · **Core page**

## The Problem

Given two positive integers $n$ and $k$, construct a minimum-length string over the digit alphabet $\{0, 1, \dots, k - 1\}$ such that every possible $n$-digit password appears as a contiguous substring at least once. Because each consecutive window of length $n$ can overlap with its predecessor in $n - 1$ characters, the theoretical lower bound on the length of such a superstring is $k^n + n - 1$.

- Constraints: $1 \le k \le 10$; $1 \le n \le 10^4$.

## Examples

```
Input:  n = 1, k = 2   -> Output: "01"   (contains "0" and "1")
Input:  n = 2, k = 2   -> Output: "00110"  ("00","01","11","10")
```

<figure>
<img src="../figures/ch06_cracking_the_safe.svg" alt="Cracking The Safe diagram"/>
</figure>

## Intuition: de Bruijn Sequences as Eulerian Circuits

Consider the example with password length `n = 2` and digit count `k = 2` (digits `0` and `1`). There are $2^2 = 4$ possible two-digit passwords: `"00"`, `"01"`, `"10"`, and `"11"`. Writing all four back-to-back (`"00011011"`) uses `8` characters, whereas overlapping each consecutive password by `n - 1 = 1` shared digit packs all four into the `5`-character string `"00110"` (`"00"`, `"01"`, `"11"`, and `"10"` slide across the string one digit at a time).

For general password length $n$ and alphabet size $k$ (using digits $\{0, 1, \dots, k - 1\}$), there are $k^n$ distinct passwords. A direct baseline that concatenates all $k^n$ passwords without overlap produces a string of length $n \cdot k^n$, far above the theoretical minimum $k^n + n - 1$ (where the first password contributes $n$ characters and each of the remaining $k^n - 1$ passwords adds one new trailing digit). Conversely, backtracking over arbitrary digit extensions to search for an optimal overlapping string explores up to $k^{k^n}$ candidate sequences in the worst case, because greedy choices can trap a walk at a suffix whose $k$ outgoing passwords are all visited while other passwords remain uncovered.

A minimum-length string containing all $k^n$ passwords of length $n$ is a de Bruijn sequence of order $n$ over an alphabet of size $k$. This combinatorial object maps directly to an Eulerian circuit on the directed de Bruijn graph $B(k, n)$, whose vertices are $(n - 1)$-digit prefixes and whose directed edges are $n$-digit passwords. Each vertex in $B(k, n)$ represents an $(n - 1)$-digit string, yielding $k^{n - 1}$ vertices in total. From any current prefix vertex $u = s_1 s_2 \dots s_{n - 1}$, there are $k$ outgoing directed edges, one for each appended digit $d \in \{0, \dots, k - 1\}$. Traversing the edge labeled $d$ forms the $n$-digit password $s_1 s_2 \dots s_{n - 1} d$ and transitions to the shifted successor vertex $v = s_2 \dots s_{n - 1} d$ obtained by dropping the leading digit $s_1$. In the algorithm, this edge traversal corresponds directly to forming `nextPassword = currentPrefix + digit`, marking it in `visited`, and recursing on `nextPassword.drop(1)`.

Every vertex $v$ can be entered by prepending any of the $k$ digits and exited by appending any of the $k$ digits, so $\text{inDegree}(v) = \text{outDegree}(v) = k$; moreover, any $(n - 1)$-digit vertex can reach any other in at most $n - 1$ digit shifts, making $B(k, n)$ balanced and strongly connected. By Euler's theorem for directed graphs, $B(k, n)$ admits an Eulerian circuit traversing all $k^n$ edges exactly once. Finding this circuit via Hierholzer's algorithm, as developed in [17.9](../ch17-advanced-graphs/reconstruct-itinerary.md), splices every closed side loop into one continuous tour in $O(k^n)$ edge visits without backtracking.

<div class="callout keyidea">
<span class="label">Key idea</span>

Modeling $(n - 1)$-digit prefixes as vertices and $n$-digit passwords as directed edges reduces minimum-length superstring construction to finding an Eulerian circuit on $B(k, n)$. Emitting each edge digit in post-order splices every side cycle into one continuous tour of $k^n$ edges, and appending the initial $(n - 1)$-zero prefix closes the first window to hit the exact lower bound $k^n + n - 1$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Recording digits in *pre-order* (before the recursive call) breaks Hierholzer's splicing invariant: if the initial walk returns to the start vertex while unvisited side cycles remain elsewhere on the stack, pre-order emission disconnects the tour across the jump. Also check the boundary case $n = 1$, where the starting prefix `"0".repeat(n - 1)` is `""` and the graph reduces to one vertex with $k$ self-loops.

</div>

Tracing `n = 2, k = 2` (starting vertex `"0"`) shows how edge marking and post-order unwinding assemble the optimal 5-character string `"01100"`:

| Step | Active Call | Candidate Edge `nextPassword` | Action | `visited` Set | `result` Buffer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `dfs("0")` | `"00"` | Unvisited; mark `"00"`, recurse `dfs("0")` | `{"00"}` | `""` |
| 2 | `dfs("0")` | `"00"`, then `"01"` | `"00"` visited; mark `"01"`, recurse `dfs("1")` | `{"00", "01"}` | `""` |
| 3 | `dfs("1")` | `"10"` | Unvisited; mark `"10"`, recurse `dfs("0")` | `{"00", "01", "10"}` | `""` |
| 4 | `dfs("0")` | `"00"`, `"01"` | Both visited; return to `dfs("1")` and append `'0'` | `{"00", "01", "10"}` | `"0"` |
| 5 | `dfs("1")` | `"11"` | Unvisited; mark `"11"`, recurse `dfs("1")` | `{"00", "01", "10", "11"}` | `"0"` |
| 6 | `dfs("1")` | `"10"`, `"11"` | Both visited; unwind appending `'1'`, `'1'`, `'0'` | `{"00", "01", "10", "11"}` | `"0110"` |
| 7 | Finish | None | Concatenate `result + "0"` -> `"01100"` | All 4 edges covered | `"01100"` |

```kotlin
val visited = mutableSetOf<String>()
val result = StringBuilder()

fun dfs(currentPrefix: String) {
    for (i in 0 until k) {
        val digit = i.toString()
        val nextPassword = currentPrefix + digit

        if (nextPassword !in visited) {
            visited.add(nextPassword)
            dfs(nextPassword.drop(1))
            result.append(digit)
        }
    }
}

dfs("0".repeat(n - 1))
return result.toString() + "0".repeat(n - 1)
```

**Post-order edge recording.** Hierholzer's algorithm appends each edge label only as the recursive call unwinds. Recording edges in post-order guarantees that side cycles discovered along the traversal are spliced into the main circuit without disconnecting the tour. Because the resulting sequence of $k^n$ edge digits represents the Eulerian circuit in reverse traversal order (which is itself a valid Eulerian circuit on the reversed graph), concatenating the initial $(n - 1)$-zero prefix at the end closes the boundary window and yields a valid de Bruijn string of length $k^n + n - 1$.

## Approach 1: Hierholzer Depth-First Search (Optimal)

```kotlin
class CrackingTheSafe {
    /**
     * @param n password length
     * @param k digit count
     * @return  shortest string with every password
     */
    fun crackSafe(n: Int, k: Int): String {
        val visited = mutableSetOf<String>()
        val result = StringBuilder()

        fun dfs(currentPrefix: String) {
            for (i in 0 until k) {
                val digit = i.toString()
                val nextPassword = currentPrefix + digit

                if (nextPassword !in visited) {
                    visited.add(nextPassword)
                    dfs(nextPassword.drop(1))
                    result.append(digit)
                }
            }
        }

        dfs("0".repeat(n - 1))
        return result.toString() + "0".repeat(n - 1)
    }
}
```

```java
import java.util.*;

public class CrackingTheSafe {
    private Set<String> visited = new HashSet<>();
    private StringBuilder result = new StringBuilder();
    private int k;

    private void dfs(String prefix) {
        for (int i = 0; i < k; i++) {
            String next = prefix + i;

            if (visited.add(next)) {
                dfs(next.substring(1));
                result.append(i);
            }
        }
    }

    /**
     * @param n password length
     * @param k digit count
     * @return  shortest string with every password
     */
    public String crackSafe(int n, int k) {
        this.k = k;
        visited.clear();
        result.setLength(0);

        String start = "0".repeat(Math.max(0, n - 1));
        dfs(start);

        return result.toString() + start;
    }
}
```

```cpp
#include <string>
#include <unordered_set>

class CrackingTheSafe {
    std::unordered_set<std::string> visited;
    std::string result;
    int k;

    void dfs(std::string prefix) {
        for (int i = 0; i < k; i++) {
            std::string next = prefix + char('0' + i);

            if (!visited.count(next)) {
                visited.insert(next);
                dfs(next.substr(1));
                result += char('0' + i);
            }
        }
    }

public:
    /**
     * @param n password length
     * @param k digit count
     * @return  shortest string with every password
     */
    std::string crackSafe(int n, int k) {
        this->k = k;
        result.clear();
        visited.clear();

        std::string start(n - 1, '0');
        dfs(start);
        return result + start;
    }
};
```

```python
def crack_safe(n: int, k: int) -> str:
    """
    @param n: password length
    @param k: digit count
    @return:  shortest string with every password
    """
    visited = set()
    result = []

    def dfs(prefix: str) -> None:
        for digit in map(str, range(k)):
            nxt = prefix + digit

            if nxt not in visited:
                visited.add(nxt)
                dfs(nxt[1:])
                result.append(digit)

    start = "0" * (n - 1)
    dfs(start)
    return "".join(result) + start
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param n password length
    /// @param k digit count
    /// @return  shortest string with every password
    pub fn crack_safe(n: i32, k: i32) -> String {
        let n = n as usize;
        let k = k as usize;
        let mut visited: HashSet<String> = HashSet::new();
        let mut result = String::new();

        fn dfs(prefix: String, k: usize, visited: &mut HashSet<String>, result: &mut String) {
            for i in 0..k {
                let next = format!("{}{}", prefix, i);

                if visited.insert(next.clone()) {
                    dfs(next[1..].to_string(), k, visited, result);
                    result.push(char::from_digit(i as u32, 10).unwrap());
                }
            }
        }

        let start = "0".repeat(n - 1);
        dfs(start.clone(), k, &mut visited, &mut result);
        result + &start
    }
}
```

## Dry Run

**Input:** `n = 2, k = 2`.

```
start = "0"
dfs("0"):
  i=0: "00" unvisited -> mark "00", call dfs("0")
    i=0: "00" visited
    i=1: "01" unvisited -> mark "01", call dfs("1")
      i=0: "10" unvisited -> mark "10", call dfs("0")
        i=0: "00" visited; i=1: "01" visited -> return
      append '0' (result = "0")
      i=1: "11" unvisited -> mark "11", call dfs("1")
        i=0: "10" visited; i=1: "11" visited -> return
      append '1' (result = "01")
    append '1' (result = "011")
  append '0' (result = "0110")
  i=1: "01" visited -> return

Final output: result + start = "0110" + "0" = "01100"
Substrings of length 2: "01", "11", "10", "00" (all 4 passwords present).
```

Both `"00110"` and `"01100"` are optimal de Bruijn sequences of length $k^n + n - 1 = 5$. The specific sequence produced depends on the order in which outgoing digits are explored; iterating digits from $0$ to $k - 1$ with post-order emission produces `"01100"`, whereas iterating from $k - 1$ down to $0$ produces `"00110"`.

## Complexity

**Time.** For password length $n$ and digit count $k$, the de Bruijn graph $B(k, n)$ contains exactly $k^n$ directed edges, and each edge is traversed once during the depth-first search. Treating string key operations as bounded by the password length, the number of edge visits determines the asymptotic runtime:

$$
T(n, k) = O(k^n)
$$

In the algorithm, the loop over digits `0` through `k - 1` inserts each of the $k^n$ passwords into `visited` once and appends its trailing digit to `result` once upon recursion unwind. (When accounting explicitly for constructing and hashing $n$-character strings per edge, the total work is $O(n \cdot k^n)$.)

**Space.** The `visited` set stores all $k^n$ distinct passwords, and the recursion stack reaches depth $O(k^n)$ in the worst case:

$$
S(n, k) = O(k^n)
$$

In memory, `visited` holds all $k^n$ password strings, `result` accumulates $k^n$ digits, and the DFS call stack can hold up to $k^n$ active frames before unwinding.

## Variants and Follow-Ups

The Eulerian-circuit formulation in this problem is the same algorithmic foundation used in **Reconstruct Itinerary** ([17.9](../ch17-advanced-graphs/reconstruct-itinerary.md)), where flights serve as directed edges and airports serve as vertices, and Hierholzer's post-order unwinding resolves dead-end branches into a single valid tour.

A common theoretical question asks why the password graph is guaranteed to be Eulerian. Every vertex corresponds to an $(n - 1)$-digit string, and every directed edge appends a single digit while discarding the leading digit. Consequently, each vertex has in-degree $k$ (from prepending any of the $k$ digits) and out-degree $k$ (from appending any of the $k$ digits). Furthermore, any $(n - 1)$-digit vertex can reach any other in at most $n - 1$ steps by shifting in the target digits one by one, establishing strong connectivity. Together, balanced degrees and strong connectivity guarantee an Eulerian circuit that visits every $n$-digit password exactly once in a minimum-length superstring.
