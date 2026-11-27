# 9.39 Apply Substitutions (Topological Resolution)

> **Source:** [`src/main/kotlin/graph/topological_sort/ApplySubstitutions.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/graph/topological_sort/ApplySubstitutions.kt) · [`src/main/kotlin/string/ApplySubstitutions.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ApplySubstitutions.kt)
> **Pattern:** dependency graph + Kahn's topological sort · **Core page**

## The Problem

Given a list of replacement rules `replacements = [[key, value], ...]` and a target string `text`, where each `value` and `text` may contain placeholders of the form `%X%` referring to keys in `replacements`, substitute every placeholder with its fully resolved value. Because a key's value may reference other keys, dependencies must be resolved transitively before producing the final output.

- Constraints: Replacement count and string lengths up to $10^5$; placeholders consist of single characters enclosed by percent signs (`%A%`, `%B%`, and so on).

## Examples

```
Input:  replacements = [["A", "abc%B%"], ["B", "xy"]], text = "%A%"
Output: "abcxy"
Explanation: Key "B" has no placeholders and resolves directly to "xy".
             Key "A" references "%B%", so "abc%B%" resolves to "abc" + "xy" = "abcxy".
             Substituting "%A%" in text yields "abcxy".
```

```
Input:  replacements = [["A", "bce"], ["B", "ace"], ["C", "abc%B%"]], text = "%A%_%B%_%C%"
Output: "bce_ace_abcace"
Explanation: "A" resolves to "bce" and "B" resolves to "ace".
             "C" expands "abc%B%" into "abc" + "ace" = "abcace".
             Replacing each placeholder in "%A%_%B%_%C%" while preserving literal "_" characters gives "bce_ace_abcace".
```

```
Input:  replacements = [["X", "%Y%z"], ["Y", "w%X%"]], text = "%X%"
Output: Unresolved (dependency cycle)
Explanation: "X" depends on "Y" and "Y" depends on "X", forming a cycle with no base key of in-degree 0, so full finite expansion does not exist.
```

<figure>
<img src="../figures/ch09_apply_substitutions.svg" alt="Apply Substitutions diagram"/>
</figure>

## Intuition: Dependency Graph Resolution in Topological Order

Consider Example 1 with `replacements = [["A", "abc%B%"], ["B", "xy"]]` and `text = "%A%"`. Key `A` cannot be finalized immediately because its value still contains `%B%`, whereas key `B` contains no placeholders and is already flat (`"xy"`). Resolving `B` first and substituting `"xy"` into `A` flattens `A` to `"abcxy"` in one step; once `A` is flat, substituting `%A%` into `text` takes a single lookup. By contrast, in Example 2 (`[["X", "%Y%z"], ["Y", "w%X%"]]`), `X` waits for `Y` and `Y` waits for `X`, so neither key is ever ready to flatten.

A direct iterative strategy repeatedly scans `text` and substitutes `%X%` with `map[X]` until a full pass produces no changes. This baseline suffers from two defects. First, on a linear dependency chain of depth $d$ (`A -> B -> ... -> Z`), each pass resolves only one layer, requiring $O(d \cdot L)$ work where $L$ is the expanded text length. Second, if any cyclic dependency exists (such as `X` referencing `%Y%` and `Y` referencing `%X%`), the convergence loop never terminates.

Modeling the replacement rules as a directed dependency graph $G = (V, E)$ resolves both ordering and cycle detection simultaneously. Here, the vertex set $V$ consists of all replacement keys, and the edge set $E$ contains a directed edge `D -> K` for every placeholder `%D%` appearing inside key `K`'s template (meaning "`D` must be fully expanded before `K`"). Processing vertices in **topological order** via Kahn's algorithm ([Course Schedule II](../ch06-graphs/course-schedule-ii.md)) tracks unresolved dependencies with `inDegree[K]`. Whenever key `K` is dequeued (`inDegree[K] == 0`), every dependency `%D%` inside `K`'s template already holds its final, placeholder-free expansion; the algorithm flattens `K` in one linear scan, updates `map[K]`, and decrements `inDegree` for every dependent key in `adjList[K]`. Once the queue empties, all acyclic keys are flat, and resolving `text` requires a single non-recursive pass.

<div class="callout keyidea">
<span class="label">Key idea</span>

Constructing edges `D -> K` for each placeholder `%D%` in `K`'s value and running Kahn's topological sort guarantees that every key is flattened exactly once after all its dependencies are resolved, reducing final `text` substitution to a single linear pass while isolating cyclic keys with non-zero residual in-degree.

</div>

<div class="callout warn">
<span class="label">Warning</span>

If a key's value references the same dependency `%D%` multiple times (for example, `A = "%B%-%B%"`), each occurrence increments `inDegree[A]` and adds an edge `B -> A`. Decrementing `inDegree[A]` once per edge in `adjList[B]` preserves exact accounting; deduplicating edges without deduplicating in-degree increments (or vice versa) causes `inDegree[A]` to remain positive and stalls resolution.

</div>

Tracing `replacements = [["A", "abc%B%"], ["B", "%C%y"], ["C", "x"]]` with `text = "%A%_%B%"` shows the in-degree countdown and bottom-up flattening before the final pass:

| Phase / Step | Dequeued Key | Template Before | Resolved Value Stored in `map` | Updated `inDegree` | Queue After Step |
|---|---|---|---|---|---|
| Graph Build | None | `A:"abc%B%"`, `B:"%C%y"`, `C:"x"` | Edges `C->B`, `B->A` | `A:1, B:1, C:0` | `[C]` |
| Pop 1 | `C` | `"x"` | `map[C] = "x"` | `A:1, B:0, C:0` | `[B]` |
| Pop 2 | `B` | `"%C%y"` | `map[B] = "xy"` | `A:0, B:0, C:0` | `[A]` |
| Pop 3 | `A` | `"abc%B%"` | `map[A] = "abcxy"` | `A:0, B:0, C:0` | `[]` |
| Final Pass | `text` | `"%A%_%B%"` | `"abcxy_xy"` | None | Done |

Any key participating in or reachable from a dependency cycle never drops to in-degree `0` and is never dequeued, so cyclic placeholders cannot trigger infinite expansion.

## Approach 1: Repeated Substitution Until Convergence

Scanning `text` and replacing `%X%` with `map[X]` until a full pass makes no changes works for shallow acyclic graphs, but it incurs $O(L \cdot d)$ time where $L$ is the expanded text length and $d$ is the maximum dependency depth, and it fails to terminate when cycles are present.

## Approach 2: Dependency Graph and Kahn's Topological Sort (Reference Implementation, Optimal)

```kotlin
import java.util.*

class ApplySubstitutions {
    fun applySubstitutions(replacements: List<List<String>>, text: String): String {
        val map = replacements.associate { it[0] to it[1] }.toMutableMap()
        val adjList = mutableMapOf<String, MutableList<String>>().withDefault { mutableListOf() }
        val inDegree = mutableMapOf<String, Int>().withDefault { 0 }

        // Build the dependency graph: for each placeholder %D% inside key's value,
        // record the edge D -> key ("D must resolve before key").
        for ((key, value) in replacements) {
            var i = 0
            while (i < value.length) {
                if (i + 2 < value.length && value[i] == '%' && value[i + 2] == '%') {
                    val depKey = value[i + 1].toString()
                    adjList[depKey]?.add(key)
                    inDegree[key] = inDegree.getOrDefault(key, 0) + 1
                    i += 3
                } else {
                    i++
                }
            }
        }

        // Kahn's algorithm: process keys with zero unresolved dependencies
        val queue: Queue<String> = LinkedList()
        for ((key, degree) in inDegree) {
            if (degree == 0) queue.add(key)
        }

        while (queue.isNotEmpty()) {
            val node = queue.poll()
            val resolvedValue = StringBuilder()

            var i = 0
            while (i < map[node]!!.length) {
                if (i + 2 < map[node]!!.length && map[node]!![i] == '%' && map[node]!![i + 2] == '%') {
                    val depKey = map[node]!![i + 1].toString()
                    resolvedValue.append(map[depKey] ?: "%$depKey%")   // dep already resolved
                    i += 3
                } else {
                    resolvedValue.append(map[node]!![i])
                    i++
                }
            }

            map[node] = resolvedValue.toString()

            // The node is now fully resolved — unblock its dependents
            for (dependent in adjList[node]!!) {
                inDegree[dependent] = inDegree[dependent]!! - 1
                if (inDegree[dependent] == 0) queue.add(dependent)
            }
        }

        // Final text: one pass, everything is flat now
        fun resolveFinalText(s: String): String {
            val sb = StringBuilder()
            var i = 0
            while (i < s.length) {
                if (i + 2 < s.length && s[i] == '%' && s[i + 2] == '%') {
                    val key = s[i + 1].toString()
                    sb.append(map[key] ?: "%$key%")
                    i += 3
                } else {
                    sb.append(s[i])
                    i++
                }
            }
            return sb.toString()
        }

        return resolveFinalText(text)
    }
}
```

```python
from collections import deque, defaultdict

def apply_substitutions(replacements, text):
    value = {k: v for k, v in replacements}
    adj = defaultdict(list)
    indeg = defaultdict(int)

    def deps(s):
        out = []
        i = 0

        while i + 2 < len(s):
            if s[i] == '%' and s[i + 2] == '%':
                out.append(s[i + 1]); i += 3
            else:
                i += 1

        return out

    for k, v in replacements:
        for d in deps(v):
            adj[d].append(k)
            indeg[k] += 1

    q = deque(k for k, v in replacements if indeg[k] == 0)

    while q:
        node = q.popleft()

        for d in deps(value[node]):
            value[node] = value[node].replace(f"%{d}%", value.get(d, f"%{d}%"))
        for dep in adj[node]:
            indeg[dep] -= 1
            if indeg[dep] == 0:
                q.append(dep)

    out, i = [], 0

    while i < len(text):
        if i + 2 < len(text) and text[i] == '%' and text[i + 2] == '%':
            out.append(value.get(text[i + 1], f"%{text[i + 1]}%")); i += 3
        else:
            out.append(text[i]); i += 1

    return "".join(out)
```

```java
import java.util.*;

class ApplySubstitutions {
    /**
     * @param replacements [key, value] pairs; values may contain %X% placeholders
     * @param text         the string to substitute into
     * @return             text with all placeholders fully resolved
     */
    public String applySubstitutions(List<List<String>> replacements, String text) {
        Map<String, String> value = new HashMap<>();
        Map<String, List<String>> adj = new HashMap<>();
        Map<String, Integer> indeg = new HashMap<>();

        for (List<String> r : replacements) {
            value.put(r.get(0), r.get(1));
            indeg.putIfAbsent(r.get(0), 0);
            adj.computeIfAbsent(r.get(0), k -> new ArrayList<>());
        }

        for (List<String> r : replacements) {
            String v = r.get(1);

            for (int i = 0; i + 2 < v.length(); i++) {
                if (v.charAt(i) == '%' && v.charAt(i + 2) == '%') {
                    String dep = String.valueOf(v.charAt(i + 1));
                    adj.computeIfAbsent(dep, k -> new ArrayList<>()).add(r.get(0));
                    indeg.put(r.get(0), indeg.get(r.get(0)) + 1);
                }
            }
        }

        Queue<String> q = new LinkedList<>();

        for (Map.Entry<String, Integer> e : indeg.entrySet())
            if (e.getValue() == 0) q.add(e.getKey());

        while (!q.isEmpty()) {
            String node = q.poll();
            String v = value.get(node);
            StringBuilder sb = new StringBuilder();

            for (int i = 0; i < v.length(); i++) {
                if (i + 2 < v.length() && v.charAt(i) == '%' && v.charAt(i + 2) == '%') {
                    String dep = String.valueOf(v.charAt(i + 1));
                    sb.append(value.getOrDefault(dep, "%" + dep + "%"));
                    i += 2;
                } else {
                    sb.append(v.charAt(i));
                }
            }
            value.put(node, sb.toString());

            for (String dep : adj.getOrDefault(node, List.of())) {
                indeg.put(dep, indeg.get(dep) - 1);
                if (indeg.get(dep) == 0) q.add(dep);
            }
        }

        StringBuilder out = new StringBuilder();

        for (int i = 0; i < text.length(); i++) {
            if (i + 2 < text.length() && text.charAt(i) == '%' && text.charAt(i + 2) == '%') {
                String key = String.valueOf(text.charAt(i + 1));
                out.append(value.getOrDefault(key, "%" + key + "%"));
                i += 2;
            } else {
                out.append(text.charAt(i));
            }
        }

        return out.toString();
    }
}
```

## Implementation Walkthrough

The algorithm separates cleanly into three sequential phases:

1. **Graph construction.** The first loop scans every replacement value for `%D%` patterns. Each match records a directed edge `adjList[D] += key` (indicating that `key` depends on `D`) and increments `inDegree[key]`. Keys with no placeholders start with in-degree 0, following the same prerequisite-to-dependent convention as [Course Schedule II](../ch06-graphs/course-schedule-ii.md).
2. **Kahn's resolution pass.** The queue is initialized with all keys of in-degree 0. When a key `node` is dequeued, all of its dependencies have already been resolved by the topological invariant. Scanning `map[node]` replaces every `%D%` with the finalized string `map[D]`. Afterward, the algorithm decrements `inDegree[dependent]` for every neighbor in `adjList[node]` and enqueues any key whose in-degree reaches 0.
3. **Final text substitution.** Once the queue empties, every acyclic key maps to a flat string containing no placeholders. A single linear pass over `text` substitutes each `%K%` from `map`, falling back to the literal placeholder `%K%` for undefined or cyclic keys.

**Comparison with the recursive variant (`string/ApplySubstitutions.kt`).** The recursive implementation repeatedly expands placeholders until the string stabilizes. While concise for acyclic inputs, it can recurse deeply and lacks cycle detection. Topological resolution guarantees deterministic execution order and exposes dependency cycles directly.

## Dry Run

**Input:** `replacements = [["A", "abc%B%"], ["B", "xy"]]`, `text = "%A%"`.

```
Graph build:
  A's value "abc%B%" contains %B% -> edge B -> A, inDegree[A] = 1
  B's value "xy" has no placeholders -> inDegree[B] = 0

Kahn:
  queue = [B]
  process B: value[B] = "xy" (already flat).  dependents of B: [A].
    inDegree[A] = 0 -> queue = [A]
  process A: value[A] = "abc" + value[B] = "abcxy".  no dependents.

Final text "%A%": one placeholder -> map[A] = "abcxy"
Output: "abcxy" ✓
```

For a cyclic input such as `[["X", "%Y%z"], ["Y", "w%X%"]]`, both `X` and `Y` receive in-degree 1. The queue starts empty, no vertex is processed, and `text = "%X%"` remains unresolved, revealing the cycle through the non-zero residual in-degrees.

## Complexity

Let $|value_i|$ denote the length of the $i$-th replacement rule's value, let $|text|$ be the length of the target string, and let $n = \sum |value_i| + |text|$ be the total input size.

**Time.** Graph construction scans each rule once, Kahn's pass flattens each acyclic key once, and the final pass scans `text` once (assuming total expanded size does not grow exponentially):

$$
T(n) = O\left(\sum |value_i| + |text|\right)
$$

**Space.** The adjacency list, in-degree table, and resolved value map store one entry per placeholder edge and per resolved rule value:

$$
S(n) = O\left(\sum |value_i|\right)
$$

## Variants and Follow-Ups

- **Course Schedule / Course Schedule II** ([6.3](../ch06-graphs/course-schedule-ii.md)): Uses the same Kahn's topological sort engine without the string-flattening step.
- **Iterate-until-stable substitution** (`string/ApplySubstitutions.kt`): A shorter recursive alternative suitable only when the input is guaranteed to be acyclic and shallow.
- **Build systems and expression DAGs**: Dependency managers and compilers such as `make` and `tsc --build` use topological sorting to schedule target compilation in dependency order.
- **Interview follow-up:** "How should cycles be reported explicitly?" Track the number of vertices dequeued during Kahn's pass. If that count is strictly less than the number of distinct keys, at least one cycle exists and the algorithm can return an error or throw an exception.
