# 8.23 Simplify Path

> **Source:** [`src/main/kotlin/string/stack/SimplifyPath.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/stack/SimplifyPath.kt)
> **Pattern:** Token-stack path resolution · **Core page**

## The Problem

Given an absolute Unix-style file path `path` (starting with `'/'`) containing directory names, single-dot segments (`"."`, meaning the current directory), double-dot segments (`".."`, meaning the parent directory), and redundant slashes (`"//"`), return its **canonical** absolute path. A canonical path starts with a single `'/'`, separates directory names with a single `'/'`, has no trailing `'/'` (unless the path is the root `"/"`), and contains no `"."` or `".."` segments. Ascending above the root directory stays at `"/"`, and names with three or more dots (such as `"..."`) are valid directory names.

- Constraints: $1 \le n \le 3000$; `path` is a valid absolute Unix path.

## Examples

```
Input:  path = "/home//foo/"
Output: "/home/foo"
Explanation: Consecutive slashes "//" collapse to a single '/' and the trailing
  slash is removed, yielding "/home/foo".

Input:  path = "/a/./b/../../c/"
Output: "/c"
Explanation: Push "a", skip ".", push "b", first ".." pops "b", second ".." pops
  "a", push "c", giving "/c".

Input:  path = "/../"
Output: "/"
Explanation: Applying ".." at the root directory cannot ascend above root, so the
  canonical path remains "/".
```

<figure>
<img src="../figures/ch08_simplify_path.svg" alt="Simplify Path diagram"/>
</figure>

## Intuition: Split on `'/'`, Push Directory Names, and Pop on `".."`

Consider `path = "/a/./b/../../c/"`. Splitting on `'/'` produces the token sequence `["", "a", ".", "b", "..", "..", "c", ""]`. Walking those tokens with a directory stack pushes `"a"`, ignores `"."`, pushes `"b"`, pops `"b"` and `"a"` on the two `".."` parent references, and pushes `"c"`, leaving `["c"]`, which joins to `"/c"`. By contrast, simplifying a Unix path via repeated string substitutions (replacing `"//"` with `"/"`, `"/./"` with `"/"`, and `"dir/.."` with `""`) is fragile and degrades to $O(n^2)$ time on an $n$-character path because chained parent references such as `"/a/b/c/../../.."` require repeated rescans and risk corrupting valid directory names containing dots such as `"..."` or `".hidden"`.

A hierarchical filesystem path is a stack of directory frames rooted at `'/'`: entering a subdirectory pushes a frame, `"."` and empty segments (from repeated slashes) leave the stack unchanged, and `".."` pops the most recently entered directory frame (or stays at root if the stack is empty). Splitting `path` on `'/'` isolates every exact component in one linear pass:

```kotlin
val tokens = path.split("/")
val stack = mutableListOf<String>()

for (token in tokens) {
    when (token) {
        "", "." -> {}
        ".." -> if (stack.isNotEmpty()) stack.removeLast()
        else -> stack.add(token)
    }
}
return "/" + stack.joinToString("/")
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Splitting on `'/'` normalizes arbitrary runs of consecutive slashes into empty tokens while isolating exact component names. A LIFO stack models directory ascent (`".."`) and descent in $O(n)$ total time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two edge cases must be preserved verbatim: (1) popping on `".."` when the stack is empty must be a no-op (ascending above root `'/'` stays at `'/'`), and (2) components with three or more dots such as `"..."` or `"..foo"` are valid Unix directory names and must be pushed rather than treated as parent traversal.

</div>

Tracing `path = "/a/./b/../../c/"` (tokens `["", "a", ".", "b", "..", "..", "c", ""]`):

| Token | Classification | Action | Stack After Step |
|---|---|---|---|
| `""` | Empty (leading slash) | Ignore | `[]` |
| `"a"` | Directory name | Push `"a"` | `["a"]` |
| `"."` | Current directory | Ignore | `["a"]` |
| `"b"` | Directory name | Push `"b"` | `["a", "b"]` |
| `".."` | Parent directory | Pop `"b"` | `["a"]` |
| `".."` | Parent directory | Pop `"a"` | `[]` |
| `"c"` | Directory name | Push `"c"` | `["c"]` |
| `""` | Empty (trailing slash) | Ignore | `["c"]` -> `"/c"` |

Joining the surviving stack elements with `"/"` and prepending `"/"` produces `"/c"` (or `"/"` when the stack is empty).

## Approach 1: Token Stack (Optimal)

Process each `/`-delimited token in one pass using a stack, then join the surviving components with a leading `'/'`.

```kotlin
class SimplifyPath {
    /**
     * @param path absolute path
     * @return     canonical path
     */
    fun simplifyPath(path: String): String {
        val tokens = path.split("/")
        val stack = mutableListOf<String>()

        for (token in tokens) {
            when (token) {
                "", "." -> {}
                ".." -> if (stack.isNotEmpty()) stack.removeLast()
                else -> stack.add(token)
            }
        }
        return "/" + stack.joinToString("/")
    }
}
```

```java
import java.util.*;

public class SimplifyPath {
    /**
     * @param path absolute path
     * @return     canonical path
     */
    public String simplifyPath(String path) {
        Deque<String> stack = new ArrayDeque<>();

        for (String token : path.split("/")) {
            if (token.isEmpty() || token.equals(".")) continue;
            if (token.equals("..")) {
                if (!stack.isEmpty()) stack.pop();
            } else {
                stack.push(token);
            }
        }

        StringBuilder sb = new StringBuilder();

        while (!stack.isEmpty()) sb.append("/").append(stack.pollLast());
        return sb.length() == 0 ? "/" : sb.toString();
    }
}
```

```cpp
#include <string>
#include <sstream>
#include <vector>

class SimplifyPath {
public:
    /**
     * @param path absolute path
     * @return     canonical path
     */
    std::string simplifyPath(std::string path) {
        std::vector<std::string> stack;
        std::string token;
        std::stringstream ss(path);

        while (std::getline(ss, token, '/')) {
            if (token.empty() || token == ".") continue;

            if (token == "..") {
                if (!stack.empty()) stack.pop_back();
            } else {
                stack.push_back(token);
            }
        }

        std::string result;

        for (auto& s : stack) result += "/" + s;
        return result.empty() ? "/" : result;
    }
};
```

```python
def simplify_path(path: str) -> str:
    """
    @param path: absolute path
    @return:     canonical path
    """
    stack = []

    for token in path.split("/"):
        if token in ("", "."):
            continue
        if token == "..":
            if stack:
                stack.pop()
        else:
            stack.append(token)

    return "/" + "/".join(stack)
```

```rust
impl Solution {
    /// @param path absolute path
    /// @return     canonical path
    pub fn simplify_path(path: String) -> String {
        let mut stack: Vec<&str> = Vec::new();

        for token in path.split('/') {
            match token {
                "" | "." => {}
                ".." => {
                    stack.pop();
                }
                _ => stack.push(token),
            }
        }

        format!("/{}", stack.join("/"))
    }
}
```

## Dry Run

**Input:** `path = "/a/./b/../../c/"`.

```
tokens: "", "a", ".", "b", "..", "..", "c", ""
stack:  ["a"] -> ["a", "b"] -> ["a"] -> [] -> ["c"]
Output: "/c"
```

## Complexity

**Time.** Single linear pass over the path characters and tokens:

$$
T(n) = O(n)
$$

**Space.** The stack stores references or copies of the surviving path components:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Interview follow-up:** *Why does `".."` pop the last segment?* Each `".."` ascends from the immediately preceding directory, and when the stack is empty at the root directory `'/'`, ascending further remains at `'/'`. A LIFO stack models this nested directory history directly.
