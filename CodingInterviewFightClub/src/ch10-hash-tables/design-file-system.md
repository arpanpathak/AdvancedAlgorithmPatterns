# 10.32 Design File System

> **Source:** [`src/main/kotlin/hashtable/DesignFileSystem.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/hashtable/DesignFileSystem.kt)
> **Pattern:** path hash map · **Core page**

## The Problem

Design an in-memory file system supporting two operations on Unix-style absolute paths (each valid path starts with `'/'`, consists of one or more non-empty lowercase letter segments separated by `'/'`, and is not `"/"` itself):

- `createPath(path, value)`: creates a new absolute path associated with integer `value` and returns `true`, provided `path` does not already exist and its immediate parent path already exists (or `path` is a top-level path such as `"/a"`). Returns `false` otherwise.
- `get(path)`: returns the integer value associated with `path`, or `-1` if `path` does not exist.

- Constraints: $2 \le \text{path.length} \le 100$; $1 \le \text{value} \le 10^9$; at most $10^4$ calls.

## Examples

```
Example 1
Input:  ["FileSystem", "createPath", "get", "createPath", "get"]
        [[], ["/a", 1], ["/a"], ["/a/b", 2], ["/a/b"]]
Output: [null, true, 1, true, 2]
Explanation:
  createPath("/a", 1)   -> true: top-level path is created with value 1.
  get("/a")             -> 1: "/a" exists and maps to 1.
  createPath("/a/b", 2) -> true: parent "/a" exists and "/a/b" is new.
  get("/a/b")           -> 2: "/a/b" exists and maps to 2.

Example 2
Input:  ["FileSystem", "createPath", "createPath", "createPath", "get"]
        [[], ["/leet", 1], ["/leet/code", 2], ["/c/d", 1], ["/c"]]
Output: [null, true, true, false, -1]
Explanation:
  createPath("/leet", 1)      -> true: top-level path created.
  createPath("/leet/code", 2) -> true: parent "/leet" already exists.
  createPath("/c/d", 1)       -> false: immediate parent "/c" does not exist.
  get("/c")                   -> -1: "/c" was never created.
```

<figure>
<img src="../figures/ch10_design_file_system.svg" alt="Design File System diagram"/>
</figure>

## Intuition: Path-to-Value Map with Parent Verification

Suppose `createPath("/a", 1)` has succeeded, and a new call requests `createPath("/a/b", 2)`. Trimming everything from the final `'/'` onward yields the immediate parent path `"/a"`. Because `"/a"` already exists in the map, `"/a/b"` is valid and can be inserted; conversely, `createPath("/c/d", 3)` strips to parent `"/c"`, which is absent, so the call fails immediately without traversing any directory tree.

Let $n$ denote the number of stored paths and $L$ denote the length of a queried path string. Storing created entries in a flat list and scanning linearly on every `createPath` or `get` call degrades to $O(n \cdot L)$ per operation, totaling $O(n^2 L)$ across $10^4$ calls. Building an explicit component-level tree (trie) achieves $O(L)$ time per operation, but requires splitting strings into path components, allocating intermediate hash-map nodes at every directory level, and walking pointer chains on every query.

When the interface supports only exact-path insertion and lookup (without directory listing or subtree deletion), the hierarchy invariant can be enforced without a tree structure. Because every valid path enters the map only after its immediate parent, induction on path depth guarantees that a path's full ancestor chain already exists if and only if its **immediate parent prefix** (the substring preceding the final `'/'`) is present in the map. In the algorithm, storing each full path string as a key in a single `HashMap<String, Int>` reduces both parent validation and value retrieval to direct $O(L)$ hash-table lookups.

<div class="callout keyidea">
<span class="label">Key idea</span>

By induction on directory depth, checking that the immediate parent prefix `parent = path[0 .. lastIndexOf('/'))` exists in a full-path hash map is both necessary and sufficient to preserve prefix-closed tree validity. Top-level paths such as `"/a"` yield an empty parent prefix `""`, which represents the implicit root directory and is always valid.

</div>

<div class="callout warn">
<span class="label">Root and duplicate guards</span>

Extracting the substring before the final `'/'` returns `""` for both `"/a"` (a valid top-level path) and `"/"` (the root itself, which cannot be created). Explicitly rejecting `path == "/"` and already-existing keys (`path in fileSystem`) before checking `parentPath` prevents overwriting stored values or inserting the bare root.

</div>

**State progression on `createPath("/a", 1)`, `createPath("/a/b", 2)`, `createPath("/c/d", 3)`, `createPath("/a", 4)`, `get("/a/b")`:**

| Operation | Extracted `parentPath` | Validation check | Return | `fileSystem` state |
| :--- | :--- | :--- | :---: | :--- |
| `createPath("/a", 1)` | `""` | Not present; empty parent (root) valid | `true` | `{"/a": 1}` |
| `createPath("/a/b", 2)` | `"/a"` | Not present; `"/a"` exists in map | `true` | `{"/a": 1, "/a/b": 2}` |
| `createPath("/c/d", 3)` | `"/c"` | `"/c"` absent from map | `false` | `{"/a": 1, "/a/b": 2}` |
| `createPath("/a", 4)` | N/A | `"/a"` already exists in map | `false` | `{"/a": 1, "/a/b": 2}` |
| `get("/a/b")` | N/A | Key found in map | `2` | `{"/a": 1, "/a/b": 2}` |

```kotlin
fun createPath(path: String, value: Int): Boolean {
    if (path in fileSystem || path == "/") return false

    val parentPath = path.substringBeforeLast("/")

    if (parentPath != "" && parentPath !in fileSystem) return false

    fileSystem[path] = value
    return true
}

fun get(path: String): Int = fileSystem[path] ?: -1
```

## Approach 1: Path Hash Map (Optimal)

```kotlin
class DesignFileSystem {
    private val fileSystem = mutableMapOf<String, Int>()

    /**
     * @param path  absolute path
     * @param value assigned value
     * @return      true if created
     */
    fun createPath(path: String, value: Int): Boolean {
        if (path in fileSystem || path == "/") return false

        val parentPath = path.substringBeforeLast("/")

        if (parentPath != "" && parentPath !in fileSystem) return false

        fileSystem[path] = value
        return true
    }

    /**
     * @param path absolute path
     * @return     value or -1
     */
    fun get(path: String): Int = fileSystem[path] ?: -1
}
```

```java
import java.util.*;

public class FileSystem {
    private final Map<String, Integer> map = new HashMap<>();

    /**
     * @param path  absolute path
     * @param value assigned value
     * @return      true if created
     */
    public boolean createPath(String path, int value) {
        if (map.containsKey(path) || path.equals("/")) return false;

        int lastSlash = path.lastIndexOf('/');
        String parent = path.substring(0, lastSlash);

        if (!parent.isEmpty() && !map.containsKey(parent)) return false;

        map.put(path, value);
        return true;
    }

    /**
     * @param path absolute path
     * @return     value or -1
     */
    public int get(String path) {
        return map.getOrDefault(path, -1);
    }
}
```

```cpp
#include <string>
#include <unordered_map>

class FileSystem {
    std::unordered_map<std::string, int> map;

public:
    /**
     * @param path  absolute path
     * @param value assigned value
     * @return      true if created
     */
    bool createPath(std::string path, int value) {
        if (map.count(path) || path == "/") return false;

        size_t pos = path.rfind('/');
        std::string parent = path.substr(0, pos);

        if (!parent.empty() && !map.count(parent)) return false;

        map[path] = value;
        return true;
    }

    /**
     * @param path absolute path
     * @return     value or -1
     */
    int get(std::string path) {
        auto it = map.find(path);
        return it == map.end() ? -1 : it->second;
    }
};
```

```python
class FileSystem:
    def __init__(self):
        self.map = {}

    def create_path(self, path: str, value: int) -> bool:
        if path in self.map or path == "/":
            return False

        parent = path.rsplit("/", 1)[0]
        if parent and parent not in self.map:
            return False

        self.map[path] = value
        return True

    def get(self, path: str) -> int:
        return self.map.get(path, -1)
```

```rust
use std::collections::HashMap;

struct FileSystem {
    map: HashMap<String, i32>,
}

impl FileSystem {
    fn new() -> Self {
        Self { map: HashMap::new() }
    }

    /// @param path  absolute path
    /// @param value assigned value
    /// @return      true if created
    fn create_path(&mut self, path: String, value: i32) -> bool {
        if self.map.contains_key(&path) || path == "/" {
            return false;
        }

        let parent = path.rsplit_once('/').map_or("", |(p, _)| p);
        if !parent.is_empty() && !self.map.contains_key(parent) {
            return false;
        }

        self.map.insert(path, value);
        true
    }

    /// @param path absolute path
    /// @return     value or -1
    fn get(&self, path: String) -> i32 {
        self.map.get(&path).map_or(-1, |&v| v)
    }
}
```

## Dry Run

**Input:** the example sequence.

```
create /a: parent "" -> ok.  get /a: 1.
create /a/b: parent /a exists -> ok.  get /a/b: 2 ✓
create /a: exists -> false ✓
```

## Complexity

**Time.** Proportional to path length $L$ for hashing and substring extraction per operation:

$$
T = O(L)
$$

**Space.** Proportional to the total length of all stored paths (or $O(n)$ entries for bounded path length):

$$
S = O(n)
$$

## Variants and Follow-Ups

- **Parent-existence contract:** Because the interface requires parent-first creation, checking the parent prefix in the hash map enforces the invariant in a single lookup without traversing a component-level trie. A trie becomes advantageous when directory listing or prefix deletion is also required.
