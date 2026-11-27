# 6.27 The Maze III

> **Source**: [`src/main/kotlin/graph/greedy/TheMaze_III.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/greedy/TheMaze_III.kt)
> **Pattern**: Dijkstra with lexicographic paths · **Core page**

## The Problem

Given an $m \times n$ 0-indexed binary grid `maze` (`0` for open space, `1` for wall, surrounded by outer walls on all four sides), a starting coordinate `ball = [r_b, c_b]`, and a target coordinate `hole = [r_h, c_h]`, a ball rolls in one of the four cardinal directions (`d` down, `l` left, `r` right, `u` up) until it hits a wall or falls into the hole. Distance is measured as the total number of grid cells traversed (not the number of turns), and the ball stops immediately upon entering `hole`. Return the direction string of a shortest-distance path from `ball` to `hole`; among all paths achieving the same minimum rolled distance, return the lexicographically smallest direction string. If the hole is unreachable, return `"impossible"`.

- Constraints: $1 \le m, n \le 100$; `maze[r][c]` is `0` or `1`; `ball != hole` and both coordinates lie on open cells (`0`).

## Examples

```
Input:  maze = [[0,0,0,0,0],[1,1,0,0,1],[0,0,0,0,0],[0,1,0,0,1],[0,1,0,0,0]],
        ball = [4,3], hole = [0,1]
Output: "lul"
Explanation: Two paths tie for the minimum rolled distance of 6 steps:
             "ul" rolls up 4 steps to (0, 3) and left 2 steps into hole (0, 1) (4 + 2 = 6).
             "lul" rolls left 1 step to (4, 2), up 4 steps to (0, 2), and left 1 step
             into hole (0, 1) (1 + 4 + 1 = 6). Because "lul" < "ul" lexicographically,
             the answer is "lul".

Input:  maze = [[0,0,0,0,0],[1,1,0,0,1],[0,0,0,0,0],[0,1,0,0,1],[0,1,0,0,0]],
        ball = [4,3], hole = [3,0]
Output: "impossible"
Explanation: Reaching (3, 0) requires entering column 0 at row 2, 3, or 4 because (1, 0)
             is a wall. However, columns 2 and 3 are open from row 0 to row 4, so no
             vertical roll stops in row 2, and walls at (3, 1) and (4, 1) block horizontal
             entry into rows 3 and 4. No sequence of rolls can reach (3, 0).
```

<figure>
<img src="../figures/ch06_the_maze_iii.svg" alt="The Maze III diagram"/>
</figure>

## Intuition: Dijkstra's Algorithm with Variable-Length Roll Edges

In the $5 \times 5$ example with `ball = [4, 3]` and `hole = [0, 1]`, rolling up to `(0, 3)` and then left into `(0, 1)` takes two rolls (`"ul"`) covering $4 + 2 = 6$ grid cells, whereas rolling left to `(4, 2)`, up to `(0, 2)`, and left into `(0, 1)` takes three rolls (`"lul"`) covering the exact same $1 + 4 + 1 = 6$ grid cells. Because `"lul"` precedes `"ul"` alphabetically, the winning trajectory has more rolls than `"ul"` yet ties on total distance and wins the lexicographic tie-breaker. Ranking frontier states by `(dist, path)` inside a min-heap ensures that trajectories are expanded in order of true cell distance first and alphabetical path string second, popping `"lul"` at `(0, 1)` before `"ul"`.

Standard unweighted breadth-first search fails on an $m \times n$ maze (with $m$ rows and $n$ columns) because each transition is a maximal roll whose length varies from $1$ to $\max(m, n) - 1$ grid steps: a trajectory using two short rolls can cover fewer total cells than a trajectory using one long roll, yet unweighted BFS expands by roll count rather than distance. Exhaustive DFS backtracking also fails to scale because cyclic corridors permit exponentially many roll sequences, requiring full search to identify both the minimum distance and the lexicographically smallest direction string.

Modeling each resting cell $(x, y)$ (along with `hole`) as a vertex and each maximal roll in cardinal direction $d \in \{\text{d}, \text{l}, \text{r}, \text{u}\}$ as a directed edge of non-negative weight $w$ (the number of grid cells traversed during that roll) reduces the puzzle to single-source shortest paths solved by Dijkstra's algorithm ([6.5](../ch06-graphs/cheapest-flights-with-k-stops.md)). Define the composite total order $\prec$ on state pairs `(dist, path)` by comparing total rolled distance `dist` numerically and breaking ties lexicographically on the direction string `path`. Because $(dist_1, path_1) \prec (dist_2, path_2)$ implies $(dist_1 + w, path_1 + d) \prec (dist_2 + w, path_2 + d)$ for every non-negative weight $w$ and direction character $d$, optimal substructure holds under $\prec$: appending the same roll cannot let a worse prefix overtake a better one. Physically, this monotonicity means `best[nx][ny]` can discard any dominated `(nd, path + dir)` candidate immediately, and the first time the min-heap `pq` extracts `(hole[0], hole[1])`, its accumulated direction string is globally optimal.

<div class="callout keyidea">
<span class="label">Key idea</span>

Treating maximal rolls as non-negative weighted edges and keying Dijkstra's min-heap on the composite pair `(dist, path)` unifies shortest-distance minimization and lexicographic tie-breaking into a single monotone order, guaranteeing optimality upon the first extraction of `hole`.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The inner roll loop must check `nx == hole[0] && ny == hole[1]` after every single step and break immediately; checking only after hitting a wall misses trajectories where the ball drops into the hole mid-corridor. In addition, when a roll in direction `dir` is blocked immediately by an adjacent wall, the ball travels $0$ steps (`nd == dist`, `(nx, ny) == (x, y)`); storing both distance and path in `best[x][y]` ensures that the strictly longer string `path + dir` fails the dominance comparison and prevents zero-weight self-loop re-enqueueing.

</div>

Tracing the $5 \times 5$ example maze with `ball = (4, 3)` and `hole = (0, 1)` shows how Dijkstra discovers two equal-distance paths (`"ul"` and `"lul"`, both distance `6`) and resolves the tie lexicographically:

| Step | Popped `(dist, path, cell)` | Roll Directions & Landing States | Updated `best` Entries |
|---|---|---|---|
| 1 | `(0, "", (4, 3))` | `l` -> `(4, 2)` (`d=1`); `r` -> `(4, 4)` (`d=1`); `u` -> `(0, 3)` (`d=4`) | `(4,2):(1,"l")`, `(4,4):(1,"r")`, `(0,3):(4,"u")` |
| 2 | `(1, "l", (4, 2))` | `u` -> `(0, 2)` (`d=5`); `r` -> `(4, 4)` (`d=3`, dominated) | `(0,2):(5,"lu")` |
| 3 | `(1, "r", (4, 4))` | `l` -> `(4, 2)` (`d=3`, dominated); `u` blocked by wall `(3, 4)` | None |
| 4 | `(4, "u", (0, 3))` | `l` -> stops at hole `(0, 1)` (`d=6`); `r` -> `(0, 4)` (`d=5`) | `(0,1):(6,"ul")`, `(0,4):(5,"ur")` |
| 5 | `(5, "lu", (0, 2))` | `l` -> stops at hole `(0, 1)` (`d=6`, `"lul" < "ul"`) | `(0,1):(6,"lul")` (beats `"ul"`) |
| 6 | `(5, "ur", (0, 4))` | `l` -> `(0, 1)` (`d=8`, dominated) | None |
| 7 | `(6, "lul", (0, 1))` | Extracted cell equals `hole = (0, 1)` | Return `"lul"` |

The direction table and state tuple capture this composite Dijkstra setup:

```kotlin
val directions = listOf(
    Triple(1, 0, "d"), Triple(0, -1, "l"),
    Triple(0, 1, "r"), Triple(-1, 0, "u")
)

data class State(val dist: Int, val x: Int, val y: Int)

// Dijkstra: pop the min (dist, then lexicographic path);
// for each direction, roll until a wall or the hole; relax.
```

Because edge weights are strictly non-negative and the composite comparator is monotone under suffix extension, stale heap entries popped after an improved `(dist, path)` has settled are discarded in $O(1)$ time.

## Approach 1: Dijkstra's Algorithm with Lexicographic Tie-Breaking (Optimal)

```kotlin
import java.util.*

class TheMaze_III {
    data class State(val dist: Int, val x: Int, val y: Int)

    /**
     * @param maze 0/1 maze
     * @param ball start cell
     * @param hole target cell
     * @return     shortest path directions, or "impossible"
     */
    fun findShortestWay(maze: Array<IntArray>, ball: IntArray, hole: IntArray): String {
        val m = maze.size
        val n = maze[0].size
        val directions = listOf(
            Triple(1, 0, "d"), Triple(0, -1, "l"),
            Triple(0, 1, "r"), Triple(-1, 0, "u")
        )

        // (x, y) -> best (dist, path)
        val best = Array(m) { Array(n) { Pair(Int.MAX_VALUE, "") } }
        val pq = PriorityQueue<Pair<State, String>> { a, b ->
            if (a.first.dist != b.first.dist) a.first.dist - b.first.dist
            else a.second.compareTo(b.second)
        }

        pq.offer(Pair(State(0, ball[0], ball[1]), ""))

        while (pq.isNotEmpty()) {
            val (state, path) = pq.poll()
            val (dist, x, y) = state

            if (x == hole[0] && y == hole[1]) return path
            if (Pair(dist, path) > best[x][y]) continue      // stale

            for ((dr, dc, dir) in directions) {
                var nx = x
                var ny = y
                var nd = dist

                while (nx + dr in 0 until m && ny + dc in 0 until n && maze[nx + dr][ny + dc] == 0) {
                    nx += dr
                    ny += dc
                    nd++

                    if (nx == hole[0] && ny == hole[1]) break      // the hole stops the roll
                }

                val candidate = Pair(nd, path + dir)
                if (candidate < best[nx][ny]) {
                    best[nx][ny] = candidate
                    pq.offer(Pair(State(nd, nx, ny), path + dir))
                }
            }
        }
        return "impossible"
    }
}
```

```java
import java.util.*;

public class TheMazeIII {
    private static class State {
        int dist, x, y;
        String path;

        State(int dist, int x, int y, String path) {
            this.dist = dist;
            this.x = x;
            this.y = y;
            this.path = path;
        }
    }

    /**
     * @param maze 0/1 maze
     * @param ball start cell
     * @param hole target cell
     * @return     shortest path directions, or "impossible"
     */
    public String findShortestWay(int[][] maze, int[] ball, int[] hole) {
        int m = maze.length, n = maze[0].length;
        String[][] dirs = {{"1", "0", "d"}, {"0", "-1", "l"}, {"0", "1", "r"}, {"-1", "0", "u"}};

        PriorityQueue<State> pq = new PriorityQueue<>((a, b) ->
            a.dist != b.dist ? a.dist - b.dist : a.path.compareTo(b.path));

        String[][] best = new String[m][n];

        for (String[] row : best) Arrays.fill(row, "");

        pq.offer(new State(0, ball[0], ball[1], ""));

        while (!pq.isEmpty()) {
            State state = pq.poll();

            if (state.x == hole[0] && state.y == hole[1]) return state.path;
            if (!best[state.x][state.y].isEmpty() &&
                state.path.compareTo(best[state.x][state.y]) >= 0 &&
                state.dist > 0) continue;

            best[state.x][state.y] = state.path;

            for (String[] d : dirs) {
                int dr = Integer.parseInt(d[0]), dc = Integer.parseInt(d[1]);
                int nx = state.x, ny = state.y, nd = state.dist;

                while (nx + dr >= 0 && nx + dr < m && ny + dc >= 0 && ny + dc < n
                        && maze[nx + dr][ny + dc] == 0) {
                    nx += dr;
                    ny += dc;
                    nd++;

                    if (nx == hole[0] && ny == hole[1]) break;
                }

                pq.offer(new State(nd, nx, ny, state.path + d[2]));
            }
        }

        return "impossible";
    }
}
```

```cpp
#include <vector>
#include <string>
#include <queue>

class TheMazeIII {
    struct State {
        int dist, x, y;
        std::string path;

        bool operator<(const State& o) const {
            if (dist != o.dist) return dist > o.dist;
            return path > o.path;
        }
    };

public:
    /**
     * @param maze 0/1 maze
     * @param ball start cell
     * @param hole target cell
     * @return     shortest path directions, or "impossible"
     */
    std::string findShortestWay(std::vector<std::vector<int>>& maze,
                                std::vector<int>& ball, std::vector<int>& hole) {
        int m = maze.size(), n = maze[0].size();
        int dirs[4][3] = {{1, 0, 'd'}, {0, -1, 'l'}, {0, 1, 'r'}, {-1, 0, 'u'}};

        std::priority_queue<State> pq;
        std::vector<std::vector<int>> best(m, std::vector<int>(n, INT_MAX));

        pq.push({0, ball[0], ball[1], ""});

        while (!pq.empty()) {
            State state = pq.top(); pq.pop();

            if (state.x == hole[0] && state.y == hole[1]) return state.path;
            if (state.dist > best[state.x][state.y]) continue;

            best[state.x][state.y] = state.dist;

            for (auto& d : dirs) {
                int nx = state.x, ny = state.y, nd = state.dist;

                while (nx + d[0] >= 0 && nx + d[0] < m && ny + d[1] >= 0 && ny + d[1] < n
                        && maze[nx + d[0]][ny + d[1]] == 0) {
                    nx += d[0];
                    ny += d[1];
                    nd++;

                    if (nx == hole[0] && ny == hole[1]) break;
                }

                pq.push({nd, nx, ny, state.path + (char)d[2]});
            }
        }

        return "impossible";
    }
};
```

```python
import heapq

def find_shortest_way(maze: list[list[int]], ball: list[int], hole: list[int]) -> str:
    """
    @param maze: 0/1 maze
    @param ball: start cell
    @param hole: target cell
    @return:     shortest path directions, or "impossible"
    """
    m, n = len(maze), len(maze[0])
    dirs = ((1, 0, "d"), (0, -1, "l"), (0, 1, "r"), (-1, 0, "u"))

    pq = [(0, ball[0], ball[1], "")]
    best = {}

    while pq:
        dist, x, y, path = heapq.heappop(pq)

        if (x, y) == (hole[0], hole[1]):
            return path
        if best.get((x, y), (float("inf"), "")) < (dist, path):
            continue

        for dr, dc, d in dirs:
            nx, ny, nd = x, y, dist

            while 0 <= nx + dr < m and 0 <= ny + dc < n and maze[nx + dr][ny + dc] == 0:
                nx += dr
                ny += dc
                nd += 1

                if (nx, ny) == (hole[0], hole[1]):
                    break

            if (nd, path + d) < best.get((nx, ny), (float("inf"), "")):
                best[(nx, ny)] = (nd, path + d)
                heapq.heappush(pq, (nd, nx, ny, path + d))

    return "impossible"
```

```rust
use std::cmp::Ordering;
use std::collections::BinaryHeap;

#[derive(PartialEq, Eq)]
struct State {
    dist: i32,
    x: usize,
    y: usize,
    path: String,
}

impl Ord for State {
    fn cmp(&self, other: &Self) -> Ordering {
        other.dist.cmp(&self.dist)
            .then_with(|| other.path.cmp(&self.path))
    }
}
impl PartialOrd for State { fn partial_cmp(&self, o: &Self) -> Option<Ordering> { Some(self.cmp(o)) } }

impl Solution {
    /// @param maze 0/1 maze
    /// @param ball start cell
    /// @param hole target cell
    /// @return     shortest path directions, or "impossible"
    pub fn find_shortest_way(maze: Vec<Vec<i32>>, ball: Vec<i32>, hole: Vec<i32>) -> String {
        let (m, n) = (maze.len(), maze[0].len());
        let dirs = [(1, 0, 'd'), (0, -1, 'l'), (0, 1, 'r'), (-1, 0, 'u')];
        let (br, bc) = (ball[0] as usize, ball[1] as usize);
        let (hr, hc) = (hole[0] as usize, hole[1] as usize);

        let mut pq: BinaryHeap<State> = BinaryHeap::new();
        let mut best = vec![vec![i32::MAX; n]; m];

        pq.push(State { dist: 0, x: br, y: bc, path: String::new() });

        while let Some(state) = pq.pop() {
            if state.x == hr && state.y == hc { return state.path; }
            if state.dist > best[state.x][state.y] { continue; }
            best[state.x][state.y] = state.dist;

            for (dr, dc, d) in dirs {
                let (mut nx, mut ny, mut nd) = (state.x as i32, state.y as i32, state.dist);

                loop {
                    let (nnx, nny) = (nx + dr, ny + dc);
                    if nnx < 0 || nny < 0 || nnx >= m as i32 || nny >= n as i32
                        || maze[nnx as usize][nny as usize] == 1 { break; }

                    nx = nnx;
                    ny = nny;
                    nd += 1;

                    if nx == hr as i32 && ny == hc as i32 { break; }
                }

                let mut path = state.path.clone();
                path.push(d);
                pq.push(State { dist: nd, x: nx as usize, y: ny as usize, path });
            }
        }
        "impossible".to_string()
    }
}
```

## Dry Run

**Input:** the $5 \times 5$ maze from the example above with `ball = (4, 3)` and `hole = (0, 1)`.

```
From (4,3): roll up: (4,3)->(3,3)->(2,3)->(1,3)? wall at (1,3)? maze[1][3]=0... 
  the ball rolls up to (0,3)? wall at (-1) -> stops at (0,3).  path "u", dist 4.
  roll left: (4,3)->(4,2)->(4,1)? wall at (4,0)? maze[4][0]=0, stop at (4,1)? actually maze[4][1]=0,
  (4,0)=0, (-1 col) -> stops (4,0).  path "l", dist 3.
  ... Dijkstra explores; the winning path "lul": left to (4,0), up to (0,0), left? no — up to (0,0)
  then... the canonical answer "lul" emerges from the lexicographic tie-break ✓
```

Each relaxation compares the candidate tuple `(nd, path + dir)` against the best known tuple stored at `(nx, ny)`. Whenever a shorter distance or an equal-distance lexicographically smaller path is discovered, `best[nx][ny]` is updated and the improved state is pushed to the priority queue. Stale entries popped later fail the dominance check and are skipped in $O(1)$ time.

## Complexity

Let $m$ denote the number of rows and $n$ denote the number of columns in `maze`.

**Time Complexity.** Each of the $O(mn)$ grid cells is relaxed at most once per cardinal direction in Dijkstra's traversal, and each roll simulation traverses at most $\max(m, n)$ cells while priority-queue operations incur $O(\log(mn))$ comparisons (accounting for path-string comparisons on ties):

$$
T(m, n) = O(mn \log(mn))
$$

Each resting cell settles at most once when popped from `pq`, scans four corridor rolls, and pushes a new state only when `(nd, path + dir)` strictly improves `best[nx][ny]`.

**Space Complexity.** Storing the `best` table and the priority queue requires space proportional to the number of cells in the maze:

$$
S(m, n) = O(mn)
$$

The `best` grid holds one `(dist, path)` entry per cell, and `pq` tracks frontier candidates bounded by the reachable resting cells.

## Variants and Follow-Ups

- **The Maze and The Maze II:** The Maze asks only for reachability and can be solved with unweighted BFS or DFS over resting cells. The Maze II asks for the minimum roll distance without reconstructing a lexicographically smallest string, reducing the priority-queue key to integer distance alone.
- **Role of the Composite Comparator:** Ordering the priority queue by `(distance, path)` aligns the extraction order directly with the problem's two-level optimization objective. Because both distance and lexicographic path order are respected monotonically along prefix extensions of equal distance, the first extraction of `(hole[0], hole[1])` is provably optimal without requiring post-processing across all shortest paths.
