# 9.23 Rank Teams By Votes

> **Source**: [`src/main/kotlin/sorting/RankTeamsByVote.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sorting/RankTeamsByVote.kt)
> **Pattern**: position-frequency sort · **Core page**

## The Problem

Given an array of strings `votes` in which each ballot ranks all participating teams, return the final team order. Teams are ordered by the highest count of first-place votes; ties are broken by second-place votes, continuing through all positions, and finally alphabetically by team letter.

- Constraints: number of votes $v \le 1000$; number of teams $n \le 26$.

## Examples

```
Input:  votes = ["ABC", "ACB", "ABC", "ACB", "ACB"]
Output: "ACB"
Explanation: Tallying (1st, 2nd, 3rd)-place vote counts per team:
             - Team A: [5, 0, 0]
             - Team C: [0, 3, 2]
             - Team B: [0, 2, 3]
             A leads on 1st-place votes (5 > 0). Between C and B (tied at 0 first-place votes),
             C wins on 2nd-place votes (3 > 2), yielding "ACB".
```

```
Input:  votes = ["WXYZ", "XYZW"]
Output: "XWYZ"
Explanation: Tallying (1st, 2nd, 3rd, 4th)-place vote counts per team:
             - Team X: [1, 1, 0, 0]
             - Team W: [1, 0, 0, 1]
             - Team Y: [0, 1, 1, 0]
             - Team Z: [0, 0, 1, 1]
             X and W tie on 1st-place votes (1 each), and X wins on 2nd-place votes (1 > 0).
             Y and Z tie on 1st-place votes (0 each), and Y wins on 2nd-place votes (1 > 0).
             Final order: "XWYZ".
```

<figure>
<img src="../figures/ch09_rank_teams_by_votes.svg" alt="Rank Teams By Votes diagram"/>
</figure>

## Intuition: Position-Count Vectors and Lexicographic Sorting

Consider the first example `votes = ["ABC","ACB","ABC","ACB","ACB"]`. Counting how many times each team finishes first, second, and third gives three small tally vectors: `A` gets `[5, 0, 0]`, `B` gets `[0, 2, 3]`, and `C` gets `[0, 3, 2]`. Comparing those tally vectors from left to right immediately ranks `A` first (`5 > 0` at index `0`), then breaks the `0`-to-`0` first-place tie between `B` and `C` at index `1` (`3 > 2`), producing `"ACB"`. Rather than re-reading ballots during sorting, the algorithm builds one tally vector per team once and sorts the teams by comparing their vectors coordinate by coordinate.

### Why Scalar Scoring and Repeated Ballot Scans Fail

Let $v$ denote the number of ballots in `votes` and $n$ denote the number of participating teams (the length of each ballot). A direct scoring baseline attempts to collapse each team $c$ into a single scalar score using positional weights $w_p$ for each zero-based rank $p \in \{0, \dots, n - 1\}$ and frequency counts $F[c][p]$ (the number of ballots placing team $c$ at rank $p$): $\sum_{p=0}^{n-1} w_p \cdot F[c][p]$. To guarantee that a single vote at rank $p$ outweighs all possible votes at later ranks $p + 1, \dots, n - 1$, each weight must satisfy $w_p > v \cdot w_{p+1}$, requiring weights up to $(v + 1)^{n-1} \le 1001^{25} \approx 10^{75}$. Because this magnitude overflows 64-bit integers, scalar weights cannot be evaluated in standard fixed-width registers without arbitrary-precision arithmetic. A second baseline avoids precomputing a table and scans all $v$ ballots inside the sort comparator; each pairwise comparison then takes $O(v \cdot n)$ time, inflating sorting cost to $O(v \cdot n^2 \log n)$.

### Position-Frequency Vector Invariant

Every ballot is a permutation of the same $n \le 26$ participating teams. Precomputing a frequency table `map[team][pos]` compresses all $v$ ballots into one non-negative integer vector $\mathbf{v}(c) = (F[c][0], F[c][1], \dots, F[c][n - 1]) \in \mathbb{Z}_{\ge 0}^n$ per team $c$ in $O(v \cdot n)$ time. The ranking rules define a strict total order $\prec$ ("ranks ahead of") on teams: team $a \prec b$ if and only if at the smallest rank index $p \in \{0, \dots, n - 1\}$ where $F[a][p] \ne F[b][p]$, the count satisfies $F[a][p] > F[b][p]$; if all $n$ coordinates are equal, $a < b$ alphabetically. In the algorithm, this relation translates directly into a sort comparator that scans index `i` from `0` to `n - 1`, returns `map[b][i] - map[a][i]` at the first differing coordinate, and falls back to `a - b` only when both vectors match everywhere. Because $\prec$ is irreflexive, asymmetric, and transitive, sorting with this lexicographic vector comparator produces the unique valid ranking.

<div class="callout keyidea">
<span class="label">Key idea</span>

Pre-aggregating ballot counts into an $n$-element vector per team separates vote counting ($O(v \cdot n)$) from comparison sorting ($O(n^2 \log n)$ with $n \le 26$), avoiding arbitrary-precision weights while preserving exact tiebreaking at every rank.

</div>

<div class="callout warn">
<span class="label">Pitfall</span>

Fixed `26 x n` arrays (used in the Java and C++ implementations) contain all-zero rows for letters that never appeared in `votes`; filtering with a `present` mask or initializing the candidate list from `votes[0]` prevents absent teams from entering the result. Pay attention to comparator signs as well: position counts sort in descending order (`count[b][i] - count[a][i]`), whereas the final character tiebreaker sorts in ascending alphabetical order (`a - b`).

</div>

### Step-by-Step State Progression

Tracing `votes = ["WXYZ", "XYZW"]` ($n = 4$):

| Stage | Team `W` Vector | Team `X` Vector | Team `Y` Vector | Team `Z` Vector | Observation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| After `"WXYZ"` | `[1, 0, 0, 0]` | `[0, 1, 0, 0]` | `[0, 0, 1, 0]` | `[0, 0, 0, 1]` | One count per rank |
| After `"XYZW"` | `[1, 0, 0, 1]` | `[1, 1, 0, 0]` | `[0, 1, 1, 0]` | `[0, 0, 1, 1]` | `W` and `X` tie at rank `0` |
| Comparator sort | `X` (`[1,1,0,0]`) | `W` (`[1,0,0,1]`) | `Y` (`[0,1,1,0]`) | `Z` (`[0,0,1,1]`) | `X` beats `W` at rank `1`; `Y` beats `Z` at rank `1` |

Joining the sorted team letters yields `"XWYZ"`.

```kotlin
val map = mutableMapOf<Char, IntArray>()
val l = votes[0].length

for (vote in votes) {
    for (i in vote.indices) {
        val c = vote[i]
        map.putIfAbsent(c, IntArray(l))
        map[c]!![i]++
    }
}

return map.keys.toList().sortedWith { a, b ->
    // compare position counts from 0 upward, then the char
    ...
}.joinToString("")
```

**Why represent each team as a vector?** The ranking rule compares first-place counts, then second-place counts, and so forth until a difference appears. This specification corresponds directly to descending lexicographic comparison on the position-frequency vectors, followed by alphabetical ordering on identical vectors.

## Approach 1: Position-Vector Sort (Optimal)

```kotlin
class RankTeamsByVote {
    /**
     * @param votes ranked votes
     * @return      final team order
     */
    fun rankTeams(votes: Array<String>): String {
        val map = mutableMapOf<Char, IntArray>()
        val l = votes[0].length

        for (vote in votes) {
            for (i in vote.indices) {
                val c = vote[i]
                map.putIfAbsent(c, IntArray(l))
                map[c]!![i]++
            }
        }

        return map.keys.toList()
            .sortedWith { a, b ->
                for (i in 0 until l) {
                    if (map[a]!![i] != map[b]!![i]) return@sortedWith map[b]!![i] - map[a]!![i]
                }
                a - b
            }
            .joinToString("")
    }
}
```

```java
import java.util.*;

public class RankTeamsByVotes {
    /**
     * @param votes ranked votes
     * @return      final team order
     */
    public String rankTeams(String[] votes) {
        int n = votes[0].length();
        int[][] count = new int[26][n];
        boolean[] present = new boolean[26];

        for (String vote : votes) {
            for (int i = 0; i < n; i++) {
                int c = vote.charAt(i) - 'A';
                present[c] = true;
                count[c][i]++;
            }
        }

        List<Character> teams = new ArrayList<>();

        for (int i = 0; i < 26; i++) if (present[i]) teams.add((char) ('A' + i));

        teams.sort((a, b) -> {
            for (int i = 0; i < n; i++) {
                if (count[a - 'A'][i] != count[b - 'A'][i])
                    return count[b - 'A'][i] - count[a - 'A'][i];
            }

            return a - b;
        });

        StringBuilder sb = new StringBuilder();

        for (char c : teams) sb.append(c);
        return sb.toString();
    }
}
```

```cpp
#include <vector>
#include <string>
#include <algorithm>

class RankTeamsByVotes {
public:
    /**
     * @param votes ranked votes
     * @return      final team order
     */
    std::string rankTeams(std::vector<std::string>& votes) {
        int n = votes[0].size();
        int count[26][26] = {};
        bool present[26] = {};

        for (auto& vote : votes) {
            for (int i = 0; i < n; i++) {
                int c = vote[i] - 'A';
                present[c] = true;
                count[c][i]++;
            }
        }

        std::string teams;

        for (int i = 0; i < 26; i++) if (present[i]) teams += (char)('A' + i);

        std::sort(teams.begin(), teams.end(), [&](char a, char b) {
            for (int i = 0; i < n; i++) {
                if (count[a - 'A'][i] != count[b - 'A'][i])
                    return count[a - 'A'][i] > count[b - 'A'][i];
            }

            return a < b;
        });

        return teams;
    }
};
```

```python
def rank_teams(votes: list[str]) -> str:
    """
    @param votes: ranked votes
    @return:      final team order
    """
    n = len(votes[0])
    counts = {ch: [0] * n for ch in set("".join(votes))}

    for vote in votes:
        for i, ch in enumerate(vote):
            counts[ch][i] += 1

    return "".join(sorted(counts, key=lambda ch: ([-c for c in counts[ch]], ch)))
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param votes ranked votes
    /// @return      final team order
    pub fn rank_teams(votes: Vec<String>) -> String {
        let n = votes[0].len();
        let mut counts: HashMap<char, Vec<i32>> = HashMap::new();

        for vote in &votes {
            for (i, ch) in vote.chars().enumerate() {
                counts.entry(ch).or_insert_with(|| vec![0; n])[i] += 1;
            }
        }

        let mut teams: Vec<char> = counts.keys().map(|&k| k).collect();
        teams.sort_by(|a, b| counts[b].cmp(&counts[a]).then_with(|| a.cmp(b)));

        teams.into_iter().collect()
    }
}
```

## Dry Run

**Input:** `votes = ["ABC","ACB","ABC","ACB","ACB"]`.

```
A: [5,0,0].  B: [0,2,3].  C: [0,3,2].
sort: A(5,0,0) first.  B vs C: pos0 tie 0.  pos1: C 3 > B 2 -> C before B.
Output: "ACB" ✓
```

## Complexity

Let $v$ be the number of ballots in `votes` and $n$ be the number of participating teams ($n \le 26$).

**Time.** Tallying all $v$ ballots of length $n$ visits each character once in $O(v \cdot n)$ time. Sorting the $n$ team keys performs $O(n \log n)$ comparisons, each scanning at most $n \le 26$ coordinates in $O(n)$ time (constant for a fixed alphabet), so the vote scan dominates:

$$
T(v, n) = O(v \cdot n + n \log n)
$$

In practice, the outer tally loop accounts for almost all runtime because $n$ is capped at $26$.

**Space.** Storing the position-frequency table for at most $26$ teams across $n$ rank slots requires:

$$
S = O(26 \cdot n)
$$

Each team entry holds one integer array of length $n$, plus the output list of $n$ sorted team characters.

## Variants and Follow-Ups

- **Interview follow-up:** *Why does lexicographic vector comparison capture the complete specification?* The voting rule prioritizes higher counts at earlier positions and falls back to alphabetical order on complete ties. Comparing the frequency vectors from index `0` to `n - 1` encodes this total order directly in the sort comparator.
