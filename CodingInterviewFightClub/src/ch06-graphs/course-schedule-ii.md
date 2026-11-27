# 6.3 Course Schedule II

> **Source:** [`src/main/kotlin/graph/topological_sort/CourseSchedule_II_BFS.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/topological_sort/CourseSchedule_II_BFS.kt)
> **Pattern:** Kahn's topological sort · **Core page**

## The Problem

Given `numCourses` courses labeled `0` through `numCourses - 1` and a list `prerequisites` where each directed pair `prerequisites[i] = [course, preReq]` indicates that `preReq` must be completed before `course` (`preReq -> course`), return any valid ordering of all `numCourses` courses that satisfies every prerequisite. If multiple valid orderings exist, return any of them. If no valid ordering exists (because the directed prerequisite graph contains a cycle), return an **empty array** `[]`. When `prerequisites` is empty, any permutation of `0..numCourses - 1` is valid.

- Constraints: $1 \le \text{numCourses} \le 2000$; $0 \le \text{prerequisites.length} \le \text{numCourses} \cdot (\text{numCourses} - 1)$; $0 \le \text{course}, \text{preReq} < \text{numCourses}$ with $\text{course} \ne \text{preReq}$; all prerequisite pairs are distinct.

## Examples

```
Input:  numCourses = 4, prerequisites = [[1,0],[2,0],[3,1],[3,2]]
Output: [0,1,2,3]
Explanation: Course 0 has in-degree 0 and must be taken first. Completing 0 unlocks
             courses 1 and 2; completing both 1 and 2 unlocks course 3. Both
             [0,1,2,3] and [0,2,1,3] satisfy all four directed edges.

Input:  numCourses = 2, prerequisites = [[0,1],[1,0]]
Output: []
Explanation: Course 0 requires course 1 and course 1 requires course 0, creating a
             directed cycle 0 -> 1 -> 0. Neither course has in-degree 0, so no valid
             schedule exists.
```

<figure>
<img src="../figures/ch06_course_schedule_ii.svg" alt="Course Schedule II diagram"/>
</figure>

## Intuition: Queueing Zero-In-Degree Vertices

Consider the four-course example `prerequisites = [[1,0],[2,0],[3,1],[3,2]]`. Course `0` has no prerequisites, so it can be taken immediately. Completing `0` satisfies the single prerequisite of both course `1` and course `2`, unlocking them next; course `3` requires both `1` and `2` (`2` prerequisites) and becomes available once both are finished. By contrast, in the two-course cycle `[[0,1],[1,0]]`, both courses start with `1` unsatisfied prerequisite, so neither can ever begin.

Modeling courses and prerequisites as a **directed graph** with $V = \text{numCourses}$ vertices and $E$ directed edges `preReq -> course` turns a valid schedule into a **topological ordering** in which every directed edge points forward. A brute-force baseline that tests permutations of all $V$ courses and checks all $E$ edges takes $O(V! \cdot E)$ time. A repeated-scan baseline that searches all $V$ vertices on every iteration to locate an unscheduled course with no unsatisfied prerequisites still takes $O(V^2 + V \cdot E)$ time, because each pass rescans every vertex even when only a few prerequisite counts changed.

**Kahn's algorithm** eliminates repeated scanning by maintaining an explicit `inDegree` count for every vertex and a FIFO queue of vertices whose `inDegree` has reached zero:

1. Compute `inDegree` for every vertex (the number of incoming prerequisite edges).
2. Seed a queue with all vertices whose `inDegree == 0`, as these courses have no unsatisfied prerequisites.
3. Repeatedly dequeue a ready vertex, append it to the output, and decrement the `inDegree` of each outgoing neighbor; enqueue any neighbor whose `inDegree` reaches `0`.

This procedure preserves a strict dependency invariant: **a vertex enters the queue if and only if every one of its prerequisites has already been dequeued and appended to `result`**. By induction on the number of vertices, a finite directed graph is a directed acyclic graph (DAG) if and only if all $V$ vertices eventually reach `inDegree == 0`. Consequently, checking `result.size == numCourses` after the queue empties is both necessary and sufficient for cycle detection.

<div class="callout keyidea">
<span class="label">Key idea</span>

Decoupling adjacency storage (`preReq -> course`) from unsatisfied dependency counts (`inDegree[course]`) reduces topological sorting to a linear-time frontier peel. Completing a vertex updates only its direct outgoing neighbors, so each vertex is enqueued at most once and each directed edge is inspected at most once, yielding $O(V + E)$ total work.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Reversing the directed edge orientation (`course -> preReq` instead of `preReq -> course`) inverts the graph and emits courses in reverse dependency order. In addition, omitting the final cardinality check `result.size == numCourses` returns an incomplete partial schedule when a cycle exists instead of the required empty array `[]`.

</div>

Tracing `numCourses = 4` with `prerequisites = [[1,0],[2,0],[3,1],[3,2]]` shows how the zero-in-degree frontier unlocks dependent courses step by step:

| Step | Event / Dequeued Course | `inDegree` `[0, 1, 2, 3]` | Queue After Step | `result` |
| :--- | :--- | :--- | :--- | :--- |
| Init | Seed vertices with `inDegree == 0` | `[0, 1, 1, 2]` | `[0]` | `[]` |
| 1 | Dequeue `0`; decrement `1`, `2` | `[0, 0, 0, 2]` | `[1, 2]` | `[0]` |
| 2 | Dequeue `1`; decrement `3` (`2 -> 1`) | `[0, 0, 0, 1]` | `[2]` | `[0, 1]` |
| 3 | Dequeue `2`; decrement `3` (`1 -> 0`) | `[0, 0, 0, 0]` | `[3]` | `[0, 1, 2]` |
| 4 | Dequeue `3`; no outgoing edges | `[0, 0, 0, 0]` | `[]` | `[0, 1, 2, 3]` |

<figure>
<img src="../figures/ch06_course_schedule_ii_trace.svg" alt="Course Schedule II Kahn's Algorithm Trace"/>
</figure>

If fewer than `numCourses` vertices are emitted when the queue empties, the remaining vertices participate in or depend on a directed cycle, and the algorithm returns `[]`.

## Approach 1: Three-Color DFS

Depth-first search with white, gray, and black vertex states detects cycles via back-edges to gray vertices and appends vertices in reverse post-order in $O(V + E)$ time. Kahn's algorithm achieves the same asymptotic complexity while making the dependency-satisfaction invariant explicit.

## Approach 2: Kahn's Algorithm (Optimal)

```kotlin
class CourseSchedule_II_BFS {
    /**
     * @param numCourses    total number of courses
     * @param prerequisites pairs [course, preReq]: preReq must come before course
     * @return              any valid course order, or an empty array if a cycle exists
     */
    fun findOrder(numCourses: Int, prerequisites: Array<IntArray>): IntArray {
        val graph = Array<MutableList<Int>>(numCourses) { mutableListOf() }
        val inDegree = IntArray(numCourses)
        val result = mutableListOf<Int>()

        // Build the graph and calculate in-degrees
        prerequisites.forEach { (course, preReq) ->
            graph[preReq].add(course)
            inDegree[course]++
        }

        // Initialize queue with courses having no prerequisites
        val queue = ArrayDeque<Int>().apply {
            inDegree.indices.filter { inDegree[it] == 0 }.forEach { add(it) }
        }

        // Perform BFS (Kahn's Algorithm)
        while (queue.isNotEmpty()) {
            queue.removeFirst().also {
                result.add(it)
                graph[it].forEach { neighbor ->
                    if (--inDegree[neighbor] == 0) queue.add(neighbor)
                }
            }
        }

        return if (result.size == numCourses) result.toIntArray() else intArrayOf()
    }
}
```

```java
import java.util.*;

public class CourseScheduleII {
    /**
     * @param numCourses    total number of courses
     * @param prerequisites pairs [course, preReq]: preReq must come before course
     * @return              any valid course order, or an empty array if a cycle exists
     */
    public int[] findOrder(int numCourses, int[][] prerequisites) {
        List<List<Integer>> graph = new ArrayList<>();

        for (int i = 0; i < numCourses; i++) graph.add(new ArrayList<>());
        int[] inDegree = new int[numCourses];

        for (int[] pre : prerequisites) {
            graph.get(pre[1]).add(pre[0]);
            inDegree[pre[0]]++;
        }

        Queue<Integer> queue = new LinkedList<>();

        for (int i = 0; i < numCourses; i++) {
            if (inDegree[i] == 0) queue.offer(i);
        }

        int[] result = new int[numCourses];
        int written = 0;

        while (!queue.isEmpty()) {
            int course = queue.poll();
            result[written++] = course;

            for (int next : graph.get(course)) {
                if (--inDegree[next] == 0) queue.offer(next);
            }
        }

        return written == numCourses ? result : new int[0];
    }
}
```

```cpp
#include <queue>
#include <vector>

class CourseScheduleII {
public:
    /**
     * @param numCourses    total number of courses
     * @param prerequisites pairs [course, preReq]: preReq must come before course
     * @return              any valid course order, or an empty array if a cycle exists
     */
    std::vector<int> findOrder(int numCourses, std::vector<std::vector<int>>& prerequisites) {
        std::vector<std::vector<int>> graph(numCourses);
        std::vector<int> inDegree(numCourses, 0);

        for (auto& pre : prerequisites) {
            graph[pre[1]].push_back(pre[0]);
            inDegree[pre[0]]++;
        }

        std::queue<int> q;

        for (int i = 0; i < numCourses; i++) {
            if (inDegree[i] == 0) q.push(i);
        }

        std::vector<int> result;

        while (!q.empty()) {
            int course = q.front();
            q.pop();
            result.push_back(course);

            for (int next : graph[course]) {
                if (--inDegree[next] == 0) q.push(next);
            }
        }

        return result.size() == (size_t)numCourses ? result : std::vector<int>{};
    }
};
```

```python
from collections import deque

def find_order(num_courses: int, prerequisites: list[list[int]]) -> list[int]:
    """
    @param num_courses:    total number of courses
    @param prerequisites:  pairs [course, pre_req]: pre_req must come before course
    @return:               any valid course order, or an empty array if a cycle exists
    """
    graph = [[] for _ in range(num_courses)]
    in_degree = [0] * num_courses

    for course, pre_req in prerequisites:
        graph[pre_req].append(course)
        in_degree[course] += 1

    queue = deque(i for i in range(num_courses) if in_degree[i] == 0)
    result = []

    while queue:
        course = queue.popleft()
        result.append(course)

        for next_course in graph[course]:
            in_degree[next_course] -= 1
            if in_degree[next_course] == 0:
                queue.append(next_course)

    return result if len(result) == num_courses else []
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param num_courses    total number of courses
    /// @param prerequisites  pairs [course, pre_req]: pre_req must come before course
    /// @return               any valid course order, or an empty array if a cycle exists
    pub fn find_order(num_courses: i32, prerequisites: Vec<Vec<i32>>) -> Vec<i32> {
        let n = num_courses as usize;
        let mut graph = vec![Vec::new(); n];
        let mut in_degree = vec![0i32; n];

        for pre in prerequisites {
            graph[pre[1] as usize].push(pre[0] as usize);
            in_degree[pre[0] as usize] += 1;
        }

        let mut queue: VecDeque<usize> = (0..n).filter(|&i| in_degree[i] == 0).collect();
        let mut result = Vec::new();

        while let Some(course) = queue.pop_front() {
            result.push(course as i32);

            for &next in &graph[course] {
                in_degree[next] -= 1;
                if in_degree[next] == 0 {
                    queue.push_back(next);
                }
            }
        }

        if result.len() == n { result } else { Vec::new() }
    }
}
```

### Reference Implementation: `AlienDictionary_BFS.kt` (BFS Counterpart of [6.8](../ch06-graphs/alien-dictionary.md))

```kotlin
class AlienDictionary_BFS {
    fun alienOrder(words: Array<String>): String {
        val graph = mutableMapOf<Char, HashSet<Char>>()
        val inDegree = mutableMapOf<Char, Int>()

        // Every letter is a node with in-degree 0 to start
        words.forEach { word ->
            word.forEach { char ->
                inDegree.putIfAbsent(char, 0)
                graph.putIfAbsent(char, hashSetOf())
            }
        }

        // Adjacent word pairs reveal one edge each
        for (i in 0 until words.size - 1) {
            val currentWord = words[i]
            val nextWord = words[i + 1]
            val minLength = minOf(currentWord.length, nextWord.length)

            for (j in 0 until minLength) {
                val currentChar = currentWord[j]
                val nextChar = nextWord[j]
                if (currentChar != nextChar) {
                    if (graph[currentChar]!!.add(nextChar)) {   // new edge?
                        inDegree[nextChar] = inDegree[nextChar]!! + 1
                    }
                    break
                }
                // Prefix contradiction: "abc" can't come before "ab"
                if (j == minLength - 1 && currentWord.length > nextWord.length) return ""
            }
        }

        // Kahn's with the filter-seeded queue
        val queue = ArrayDeque<Char>().apply {
            addAll(inDegree.filter { it.value == 0 }.keys)
        }
        val result = StringBuilder()

        while (queue.isNotEmpty()) {
            val char = queue.removeFirst()
            result.append(char)
            graph[char]?.forEach { neighbor ->
                inDegree[neighbor] = inDegree[neighbor]!! - 1
                if (inDegree[neighbor] == 0) queue.add(neighbor)
            }
        }

        // Cycle check: all letters emitted?
        return if (result.length == inDegree.size) result.toString() else ""
    }
}
```

Compared with the three-state DFS in [6.8](../ch06-graphs/alien-dictionary.md), this **Kahn's BFS counterpart** builds the same directed edges while using an in-degree map and a queue, replacing the `VISITING` recursion state with the final length check `result.length == inDegree.size`.

## Dry Run

**Input:** `numCourses = 4`, `prerequisites = [[1,0],[2,0],[3,1],[3,2]]`

```
graph: 0 -> [1,2], 1 -> [3], 2 -> [3], 3 -> []
inDegree: [0, 1, 1, 2]
queue: [0]

pop 0   -> result=[0]; unlock 1 (deg 1->0, enqueue), unlock 2 (deg 1->0, enqueue)
queue: [1,2]
pop 1   -> result=[0,1]; unlock 3 (deg 2->1, not ready)
queue: [2]
pop 2   -> result=[0,1,2]; unlock 3 (deg 1->0, enqueue)
queue: [3]
pop 3   -> result=[0,1,2,3]; no neighbors
queue: []

result.size == 4 == numCourses -> return [0,1,2,3] ✓   (valid: every prereq precedes its course)
```

For `prerequisites = [[0,1],[1,0]]`, both vertices start with in-degree `1`, the queue initializes empty, `result` remains empty, and `0 != 2` triggers returning `[]`.

## Complexity

**Time.** Let $V = \text{numCourses}$ be the number of courses and $E$ be the number of directed prerequisite edges. Each vertex is dequeued at most once and each directed edge is examined at most once:

$$
T(V, E) = O(V + E)
$$

In the algorithm, each course enters and leaves the FIFO queue at most once, and each prerequisite edge executes a single decrement of `inDegree[neighbor]`.

**Space.** The adjacency list, in-degree array, queue, and output array require linear space:

$$
S(V, E) = O(V + E)
$$

The adjacency list holds $V$ lists totaling $E$ edges, while `inDegree`, the queue, and `result` each store at most $V$ course indices.

## Variants and Follow-Ups

- **Course Schedule I** ([`src/main/kotlin/graph/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/graph/)): uses the identical algorithm but returns a boolean indicating whether `result.size == numCourses`.
- **Parallel Courses** ([`src/main/kotlin/graph/dp/ParallelCourses_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/dp/ParallelCourses_II.kt)): processes Kahn's queue level by level (using the level boundary from [5.2](../ch05-trees/binary-tree-level-order-traversal.md)), where the number of BFS levels equals the minimum number of semesters.
- **Alien Dictionary** ([6.8](alien-dictionary.md)): derives precedence edges from adjacent sorted words before running topological sort.
- **DFS variant** ([`src/main/kotlin/graph/topological_sort/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin/graph/topological_sort/)): uses three-color marking with post-order emission in $O(V + E)$ time.
- **Design question:** *Why is comparing the emitted count against $V$ both necessary and sufficient for cycle detection?* Every finite DAG contains at least one vertex of in-degree zero, so by induction Kahn's algorithm processes all $V$ vertices when no cycle exists. Conversely, every vertex on a directed cycle has an incoming edge from another cycle member, keeping its in-degree at least `1` permanently. Hence `count == V` holds if and only if the graph is acyclic.
