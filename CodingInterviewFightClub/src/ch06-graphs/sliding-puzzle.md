# 6.25 Sliding Puzzle

> **Source**: [`src/main/kotlin/math/SlidingPuzzle.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/SlidingPuzzle.kt)
> **Pattern**: board-state BFS · **Core page**

## The Problem

Given a $2 \times 3$ sliding puzzle `board` containing a permutation of the digits `0` through `5`, where `0` represents the empty slot, one legal move swaps `0` with any 4-directionally (orthogonally) adjacent tile (up, down, left, or right; diagonal swaps are forbidden). Return the minimum number of moves required to reach the solved configuration `[[1, 2, 3], [4, 5, 0]]` (row-major string `"123450"`), or `-1` if the board is unsolvable. If `board` is already solved, return `0`.

- Constraints: `board.length == 2` and `board[i].length == 3`; `board` contains each integer in $\{0, 1, 2, 3, 4, 5\}$ exactly once.

## Examples

```
Input:  board = [[1,2,3],[4,0,5]]
Output: 1
Explanation: Swapping 0 with the adjacent tile 5 on its right reaches [[1,2,3],[4,5,0]]
             in 1 move.

Input:  board = [[4,1,2],[5,0,3]]
Output: 5
Explanation: Swapping 0 along the sequence left (5), up (4), right (1), right (2), and
             down (3) transitions 412503 -> 412053 -> 012453 -> 102453 -> 120453 -> 123450
             in 5 moves, which is minimal.

Input:  board = [[1,2,3],[5,4,0]]
Output: -1
Explanation: Ignoring 0, [1,2,3,5,4] has 1 inversion (odd parity), whereas the solved
             state [1,2,3,4,5] has 0 inversions (even parity). Every legal move preserves
             inversion parity on a 2x3 board, so no sequence of moves can solve it.
```

<figure>
<img src="../figures/ch06_sliding_puzzle.svg" alt="Sliding Puzzle diagram"/>
</figure>

## Intuition: Serialize Board Configurations as Strings for State-Space BFS

Reading `board = [[1,2,3],[4,0,5]]` row by row flattens the $2 \times 3$ grid into the 6-character string `"123405"`, placing the empty slot `'0'` at index `4` (row `1`, column `1`). Swapping `'0'` one step right with `'5'` at index `5` yields `"123450"` in `1` move. On a harder board such as `[[4,1,2],[5,0,3]]` (`"412503"`), breadth-first search explores every 1-move board, then every 2-move board, and so on level by level until `"123450"` first appears at depth `5`.

A recursive depth-first search (DFS) or naive backtracking traversal over legal tile swaps fails for two structural reasons. First, the state space of board configurations is undirected and cyclic: swapping `'0'` with an adjacent tile and reversing the move returns to the prior state, producing infinite recursion unless visited configurations are tracked. Second, even with a visited set, DFS discovers an arbitrary path to `"123450"` rather than a shortest path; finding the minimum move count via DFS requires enumerating all simple paths across the state space, incurring exponential redundancy.

Serializing the $2 \times 3$ board in row-major order establishes a bijection between board configurations and permutations of `"012345"`. Each legal move swaps `'0'` at 0-based linear index $z \in \{0, \dots, 5\}$ with an orthogonally adjacent index in the $2 \times 3$ grid, defining an unweighted, undirected implicit state graph $G = (V, E)$ whose vertex set $V$ contains board strings and whose edge set $E$ connects boards differing by one legal swap, analogous to [6.1](word-ladder.md). Because every transition has unit weight, breadth-first search (BFS) from `start` maintains the level-order invariant: every state dequeued at depth $d$ (after $d$ swaps) is reached in exactly $d$ swaps, and no shorter move sequence to that configuration exists. In the algorithm, each popped `(current, moves)` pair locates `'0'`, generates up to `3` adjacent swap strings, inserts each unseen string into `visited`, and enqueues it with `moves + 1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Flattening the $2 \times 3$ grid into a 6-character string maps the puzzle onto an unweighted implicit graph of at most $6! = 720$ vertices. Because all swap edges have unit cost, breadth-first search guarantees that the first dequeue of `"123450"` yields the minimum number of moves.

</div>

<div class="callout warn">
<span class="label">Warning</span>

A successor configuration must be inserted into `visited` at enqueue time rather than at dequeue time; deferring insertion allows multiple depth-$d$ states to enqueue the same depth-$(d+1)$ configuration repeatedly. Furthermore, the $6! = 720$ permutations partition into two disconnected inversion-parity components of $360$ states each, so returning `-1` upon queue exhaustion is mandatory for unsolvable boards such as `[[1,2,3],[5,4,0]]`.

</div>

Tracing `board = [[4,1,2],[5,0,3]]` (`start = "412503"`) shows the level-by-level frontier expansion along the optimal 5-move chain to `"123450"`:

| Depth (`moves`) | Dequeued State | `'0'` Index `(r, c)` | Newly Enqueued States (Unvisited) | Optimal Branch Progress |
|---|---|---|---|---|
| `0` | `"412503"` | `4` `(1, 1)` | `"402513"`, `"412053"`, `"412530"` | Swap `'0'` left to index `3` -> `"412053"` |
| `1` | `"412053"` | `3` `(1, 0)` | `"012453"` | Swap `'0'` up to index `0` -> `"012453"` |
| `2` | `"012453"` | `0` `(0, 0)` | `"102453"` | Swap `'0'` right to index `1` -> `"102453"` |
| `3` | `"102453"` | `1` `(0, 1)` | `"120453"`, `"152403"` | Swap `'0'` right to index `2` -> `"120453"` |
| `4` | `"120453"` | `2` `(0, 2)` | `"123450"` | Swap `'0'` down to index `5` -> `"123450"` |
| `5` | `"123450"` | `5` `(1, 2)` | Target reached | Return `5` |

The core state-space BFS loop implements this transition structure directly:

```kotlin
val start = board.flatMap { it.asIterable() }.joinToString("")
if (start == target) return 0

val queue: Queue<Pair<String, Int>> = LinkedList()
queue.offer(start to 0)
visited.add(start)

while (queue.isNotEmpty()) {
    val (current, moves) = queue.poll()
    if (current == target) return moves

    val zeroIndex = current.indexOf('0')
    for (swapIndex in neighbors[zeroIndex]) {
        val next = current.toCharArray().apply { ... swap ... }.concatToString()
        if (visited.add(next)) queue.offer(next to moves + 1)
    }
}
return -1
```

**Why use a static neighbor table or index arithmetic?** The legal swap positions for `'0'` depend solely on its index in the flattened 6-character string. Either a 6-entry adjacency table or row-column coordinate conversion (`row = idx / 3`, `col = idx % 3`) generates valid transitions cleanly, following the neighbor-generation pattern of [6.1](word-ladder.md).

## Approach 1: Board-State BFS (Reference Implementation, Optimal)

```kotlin
import java.util.*

class SlidingPuzzle {
    /**
     * @param board 2x3 puzzle board
     * @return      min moves to "123450", or -1
     */
    fun slidingPuzzle(board: Array<IntArray>): Int {
        val target = "123450"
        val start = board.flatMap { it.asIterable() }.joinToString("")
        if (start == target) return 0

        val dirs = listOf(1 to 0, -1 to 0, 0 to 1, 0 to -1)
        val visited = mutableSetOf<String>()
        val queue: Queue<Pair<String, Int>> = LinkedList()
        queue.offer(start to 0)
        visited.add(start)

        while (queue.isNotEmpty()) {
            val (current, moves) = queue.poll()
            if (current == target) return moves

            val zeroIndex = current.indexOf('0')
            val (zeroRow, zeroCol) = zeroIndex / 3 to zeroIndex % 3

            for ((dr, dc) in dirs) {
                val nr = zeroRow + dr
                val nc = zeroCol + dc
                if (nr in 0 until 2 && nc in 0 until 3) {
                    val swapIndex = nr * 3 + nc
                    val chars = current.toCharArray()
                    chars[zeroIndex] = chars[swapIndex]
                    chars[swapIndex] = '0'
                    val next = chars.concatToString()

                    if (visited.add(next)) queue.offer(next to moves + 1)
                }
            }
        }
        return -1
    }
}
```

```java
import java.util.*;

public class SlidingPuzzle {
    private static final int[][] DIRS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    /**
     * @param board 2x3 puzzle board
     * @return      min moves to "123450", or -1
     */
    public int slidingPuzzle(int[][] board) {
        String target = "123450";
        StringBuilder sb = new StringBuilder();

        for (int[] row : board) for (int v : row) sb.append(v);
        String start = sb.toString();

        if (start.equals(target)) return 0;

        Set<String> visited = new HashSet<>();
        Queue<String> queue = new LinkedList<>();
        queue.offer(start);
        visited.add(start);
        int moves = 0;

        while (!queue.isEmpty()) {
            int size = queue.size();

            for (int i = 0; i < size; i++) {
                String cur = queue.poll();
                if (cur.equals(target)) return moves;

                int z = cur.indexOf('0');
                int r = z / 3, c = z % 3;

                for (int[] d : DIRS) {
                    int nr = r + d[0], nc = c + d[1];
                    if (nr >= 0 && nr < 2 && nc >= 0 && nc < 3) {
                        char[] chars = cur.toCharArray();
                        chars[z] = chars[nr * 3 + nc];
                        chars[nr * 3 + nc] = '0';

                        String next = new String(chars);
                        if (visited.add(next)) queue.offer(next);
                    }
                }
            }
            moves++;
        }

        return -1;
    }
}
```

```cpp
#include <string>
#include <queue>
#include <unordered_set>

class SlidingPuzzle {
    int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

public:
    /**
     * @param board 2x3 puzzle board
     * @return      min moves to "123450", or -1
     */
    int slidingPuzzle(std::vector<std::vector<int>>& board) {
        std::string start;

        for (auto& row : board) for (int v : row) start += std::to_string(v);

        if (start == "123450") return 0;

        std::queue<std::string> queue;
        std::unordered_set<std::string> visited;
        queue.push(start);
        visited.insert(start);
        int moves = 0;

        while (!queue.empty()) {
            int size = queue.size();

            for (int i = 0; i < size; i++) {
                std::string cur = queue.front(); queue.pop();
                if (cur == "123450") return moves;

                int z = cur.find('0');
                int r = z / 3, c = z % 3;

                for (auto& d : dirs) {
                    int nr = r + d[0], nc = c + d[1];
                    if (nr >= 0 && nr < 2 && nc >= 0 && nc < 3) {
                        std::swap(cur[z], cur[nr * 3 + nc]);
                        if (visited.insert(cur).second) queue.push(cur);
                        std::swap(cur[z], cur[nr * 3 + nc]);   // restore
                    }
                }
            }
            moves++;
        }

        return -1;
    }
};
```

```python
from collections import deque

def sliding_puzzle(board: list[list[int]]) -> int:
    """
    @param board: 2x3 puzzle board
    @return:      min moves to "123450", or -1
    """
    start = "".join(str(v) for row in board for v in row)
    if start == "123450":
        return 0

    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    queue = deque([(start, 0)])
    visited = {start}

    while queue:
        cur, moves = queue.popleft()
        if cur == "123450":
            return moves

        z = cur.index("0")
        r, c = divmod(z, 3)

        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 2 and 0 <= nc < 3:
                chars = list(cur)
                chars[z], chars[nr * 3 + nc] = chars[nr * 3 + nc], chars[z]
                nxt = "".join(chars)

                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, moves + 1))

    return -1
```

```rust
use std::collections::{HashSet, VecDeque};

impl Solution {
    /// @param board 2x3 puzzle board
    /// @return      min moves to "123450", or -1
    pub fn sliding_puzzle(board: Vec<Vec<i32>>) -> i32 {
        let start: String = board.iter().flatten().map(|v| (b'0' + *v as u8) as char).collect();
        if start == "123450" { return 0; }

        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];
        let mut queue: VecDeque<(String, i32)> = VecDeque::new();
        let mut visited: HashSet<String> = HashSet::new();
        queue.push_back((start.clone(), 0));
        visited.insert(start);

        while let Some((cur, moves)) = queue.pop_front() {
            if cur == "123450" { return moves; }

            let z = cur.find('0').unwrap();
            let (r, c) = (z / 3, z % 3);

            for (dr, dc) in dirs {
                let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                if nr >= 0 && nr < 2 && nc >= 0 && nc < 3 {
                    let mut chars: Vec<char> = cur.chars().collect();
                    let swap = nr as usize * 3 + nc as usize;
                    chars.swap(z, swap);

                    let next: String = chars.into_iter().collect();
                    if visited.insert(next.clone()) {
                        queue.push_back((next, moves + 1));
                    }
                }
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `board = [[4,1,2],[5,0,3]]`.

```
start "412503".  BFS level 0: "412503".
level 1: 0 at index 4 (row 1, col 1): neighbors (0,1)->idx1: swap -> "412053"; (1,0)->idx3: "410523";
          (1,2)->idx5: "412530".  three states.
level 2: ... eventually "123450" found at level 5 ✓ (the known answer)
```

Breadth-first search guarantees optimality on this unweighted state graph: when `"123450"` is dequeued for the first time, every shorter move sequence has already been examined. Representing each board as an immutable string makes hash-based visited tracking direct over the bounded $6! = 720$ state space.

## Complexity

**Time.** There are at most $6! = 720$ permutations of the six tiles, and each popped state checks at most $4$ orthogonal directions:

$$
T = O(6! \cdot 4) = O(1)
$$

Because `visited` admits each 6-character board string into the queue at most once, the BFS explores at most $720$ vertices (in fact at most $360$ in the reachable parity component) and performs constant-size string swaps per vertex.

**Space.** The visited set and BFS queue hold at most all $6! = 720$ board permutations:

$$
S = O(6!) = O(1)
$$

Each entry in the `visited` hash set and FIFO queue is a fixed-length 6-character string, so total auxiliary memory is bounded by a small constant.

## Variants and Follow-Ups

- **Word Ladder** ([6.1](word-ladder.md)): the general implicit-graph BFS template over string states.
- **Interview follow-up:** "Why flatten the board to a string?" Immutable strings are directly hashable and comparable in every standard library, and the $2 \times 3$ board geometry maps cleanly to linear index arithmetic (`row * 3 + col`). This applies the hashable-state principle of [6.1](word-ladder.md) directly.
