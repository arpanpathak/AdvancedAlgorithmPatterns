# 4.10 Copy List With Random Pointer

> **Source:** [`src/main/kotlin/linkedlist/CopyLinkedListWithRandomPointer.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/CopyLinkedListWithRandomPointer.kt)
> **Pattern:** Node-map deep copy · **Core page**

## The Problem

Given the head of a linked list of length $n$ in which each node contains an integer `val`, a `next` pointer to the following node (or `null` at the tail), and a `random` pointer that may reference any node in the list (including itself) or `null`, construct and return a deep copy of the list. The returned list must consist of $n$ newly allocated nodes whose values, `next` topology, and `random` topology are isomorphic to the input list, with no pointer in the copy referencing any node of the original list. If `head` is `null`, return `null`.

- **Constraints:** $0 \le n \le 1000$; $-10^4 \le \text{node.val} \le 10^4$; each `random` pointer is either `null` or points to a node in the list.

## Examples

**Example 1:**
- **Input:** `head = [[7, null], [13, 0], [11, 4], [10, 2], [1, 0]]` (each pair `[val, random_index]` gives the node value and the 0-based index of its `random` target, or `null`)
- **Output:** `[[7, null], [13, 0], [11, 4], [10, 2], [1, 0]]` (five newly allocated nodes)
- **Explanation:** Five fresh nodes `7' -> 13' -> 11' -> 10' -> 1' -> null` are allocated at indices `0` through `4`. Their `random` pointers mirror the original indices strictly among the cloned nodes: `7'.random = null`, `13'.random = 7'` (index `0`), `11'.random = 1'` (forward jump to index `4`), `10'.random = 11'` (backward jump to index `2`), and `1'.random = 7'` (shared target at index `0`). None of the returned nodes share memory identity with the input nodes.

**Example 2:**
- **Input:** `head = [[1, 1], [2, 1]]`
- **Output:** `[[1, 1], [2, 1]]` (two newly allocated nodes)
- **Explanation:** Original node `0` (`1`) has both `next` and `random` pointing to node `1` (`2`), while node `1` (`2`) has `next = null` and a self-loop `random` pointing to itself. The deep copy allocates fresh nodes `1'` and `2'` wired with `1'.next = 2'`, `1'.random = 2'`, `2'.next = null`, and `2'.random = 2'`.

<figure>
<img src="../figures/ch04_copy_list_with_random_pointer.svg" alt="Copy List With Random Pointer diagram"/>
</figure>

## Intuition: Two-Phase Clone and Wire

Consider copying `7 -> 13 -> 11 -> 10 -> 1` where node `11` has a `random` pointer jumping forward to node `1`, and both `13` and `1` have `random` pointers pointing back to `7`. If an algorithm tries to allocate and wire pointers in a single left-to-right pass, arriving at `11` creates an immediate obstacle: node `1`'s clone has not been allocated yet, and allocating a fresh clone on demand whenever a `random` pointer is seen would duplicate shared targets like `7`.

Separating **node allocation** from **edge wiring** resolves both obstacles cleanly. Pass 1 walks the original list once to allocate one fresh clone per original node (`7'`, `13'`, `11'`, `10'`, `1'`) and records the exact one-to-one mapping `original -> clone` in a hash map (`nodeMap`, [10.x](../ch10-hash-tables/pattern-primer.md)). Pass 2 walks the original list a second time and translates both `curr.next` and `curr.random` through `nodeMap` in $O(1)$ expected time:

```kotlin
val nodeMap = mutableMapOf<Node, Node>()

// pass 1: clone every node, map old -> new
var curr = head
while (curr != null) {
    nodeMap[curr] = Node(curr.`val`)
    curr = curr.next
}

// pass 2: wire the pointers through the map
curr = head
while (curr != null) {
    nodeMap[curr]?.next = curr.next?.let { nodeMap[it] }
    nodeMap[curr]?.random = curr.random?.let { nodeMap[it] }
    curr = curr.next
}

return nodeMap[head]
```

<figure>
<img src="../figures/ch04_copy_list_with_random_pointer_phases.svg" alt="Copy List With Random Pointer explicit map vs interleaved bijection diagram"/>
</figure>

**Bijection invariant:** Let $u$ denote any reachable node in the original list, and let $f(u) = \text{nodeMap}[u]$ denote its unique cloned node created in Pass 1 (with the convention $f(\text{null}) = \text{null}$). Pass 2 enforces:

$$
f(u).\text{next} = f(u.\text{next}), \qquad f(u).\text{random} = f(u.\text{random})
$$

Physically, every `next` and `random` pointer on clone $f(u)$ is wired by a single $O(1)$ hash lookup on the original target, preserving forward pointers, backward pointers, shared targets, and self-loops without duplicating any node. This is the exact memoize-before-wire discipline used in Clone Graph ([6.2](../ch06-graphs/clone-graph.md)).

<div class="callout keyidea">
<span class="label">Key idea</span>

Establishing a complete `original -> clone` bijection before wiring edges guarantees that every forward, backward, or cyclic `random` target resolves in $O(1)$ time to its unique cloned instance without duplicating nodes or mutating the input list.

</div>

<div class="callout warn">
<span class="label">Reference Identity vs. Value Keying</span>

The map must be keyed by **node identity** (object reference or memory address, such as `Rc::as_ptr(&node) as usize` in Rust), never by `node.val`, because distinct nodes frequently hold identical integer values. Also guard `head == null` before dereferencing and map `null` targets to `null`.

</div>

### State Progression

Tracing `7 -> 13 -> 11` with `random`: `7 -> null`, `13 -> 7`, `11 -> 11` (self-loop):

| Phase | Current `curr` | Action on `nodeMap` / Clone Fields | Invariant Preserved |
| :--- | :--- | :--- | :--- |
| Pass 1 | `7`, `13`, `11` | Allocate `7'`, `13'`, `11'`; populate `{7: 7', 13: 13', 11: 11'}` | Every target exists in `nodeMap` |
| Pass 2, Step 1 | `7` | `7'.next = map[13] = 13'`, `7'.random = null` | Null `random` preserved |
| Pass 2, Step 2 | `13` | `13'.next = map[11] = 11'`, `13'.random = map[7] = 7'` | Backward `random` resolved |
| Pass 2, Step 3 | `11` | `11'.next = null`, `11'.random = map[11] = 11'` | Self-loop preserved on clone |

## Approach 1: Interleaved Cloning ($O(1)$ Auxiliary Space)

Insert each cloned node immediately after its original (`old.next = clone; clone.next = oldNext`), set `clone.random = old.random.next`, and then separate the interleaved list into original and cloned chains. This eliminates the hash map at the cost of temporarily mutating the input list.

## Approach 2: Node Map (Optimal Clarity)

```kotlin
class CopyLinkedListWithRandomPointer {
    class Node(var `val`: Int) {
        var next: Node? = null
        var random: Node? = null
    }

    /**
     * @param node list head
     * @return     deep copy with all pointers mirrored
     */
    fun copyRandomList(node: Node?): Node? {
        if (node == null) return null

        val nodeMap = mutableMapOf<Node, Node>()

        var curr = node
        while (curr != null) {
            nodeMap[curr] = Node(curr.`val`)
            curr = curr.next
        }

        curr = node
        while (curr != null) {
            nodeMap[curr]?.next = curr.next?.let { nodeMap[it] }
            nodeMap[curr]?.random = curr.random?.let { nodeMap[it] }
            curr = curr.next
        }
        return nodeMap[node]
    }
}
```

```java
import java.util.*;

public class CopyListWithRandomPointer {
    static class Node {
        int val;
        Node next, random;
        Node(int v) { val = v; }
    }

    /**
     * @param head list head
     * @return     deep copy with all pointers mirrored
     */
    public Node copyRandomList(Node head) {
        if (head == null) return null;

        Map<Node, Node> map = new HashMap<>();

        for (Node cur = head; cur != null; cur = cur.next) {
            map.put(cur, new Node(cur.val));
        }

        for (Node cur = head; cur != null; cur = cur.next) {
            map.get(cur).next = map.get(cur.next);
            map.get(cur).random = map.get(cur.random);
        }

        return map.get(head);
    }
}
```

```cpp
#include <unordered_map>

class CopyListWithRandomPointer {
    struct Node {
        int val;
        Node* next;
        Node* random;
        Node(int v) : val(v), next(nullptr), random(nullptr) {}
    };

public:
    /**
     * @param head list head
     * @return     deep copy with all pointers mirrored
     */
    Node* copyRandomList(Node* head) {
        if (!head) return nullptr;

        std::unordered_map<Node*, Node*> map;

        for (Node* cur = head; cur; cur = cur->next) {
            map[cur] = new Node(cur->val);
        }

        for (Node* cur = head; cur; cur = cur->next) {
            map[cur]->next = map[cur->next];
            map[cur]->random = map[cur->random];
        }

        return map[head];
    }
};
```

```python
def copy_random_list(head: "Optional[Node]") -> "Optional[Node]":
    """
    @param head: list head
    @return:     deep copy with all pointers mirrored
    """
    if not head:
        return None

    node_map = {}
    cur = head

    while cur:
        node_map[cur] = Node(cur.val)
        cur = cur.next

    cur = head

    while cur:
        node_map[cur].next = node_map.get(cur.next)
        node_map[cur].random = node_map.get(cur.random)
        cur = cur.next

    return node_map[head]
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
    random: Option<NodeIndex>,
}

struct RandomListArena {
    nodes: Vec<Node>,
}

impl RandomListArena {
    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next: None, random: None });
        idx
    }

    fn copy_random_list(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let head_idx = head?;
        let mut map: HashMap<NodeIndex, NodeIndex> = HashMap::new();

        // Pass 1: allocate a clone for every reachable node
        let mut cur = Some(head_idx);

        while let Some(idx) = cur {
            let val = self.nodes[idx].val;
            let clone_idx = self.alloc(val);
            map.insert(idx, clone_idx);
            cur = self.nodes[idx].next;
        }

        // Pass 2: wire next and random indices through the map
        cur = Some(head_idx);

        while let Some(idx) = cur {
            let clone_idx = map[&idx];
            let next_clone = self.nodes[idx].next.and_then(|n| map.get(&n).map(|&v| v));
            let rand_clone = self.nodes[idx].random.and_then(|r| map.get(&r).map(|&v| v));

            self.nodes[clone_idx].next = next_clone;
            self.nodes[clone_idx].random = rand_clone;
            cur = self.nodes[idx].next;
        }

        map.get(&head_idx).map(|&v| v)
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

impl Solution {
    /// @param head list head
    /// @return     deep copy with all pointers mirrored
    pub fn copy_random_list(head: Option<Rc<RefCell<Node>>>) -> Option<Rc<RefCell<Node>>> {
        let mut map: HashMap<usize, Rc<RefCell<Node>>> = HashMap::new();

        let mut cur = head.clone();

        while let Some(node) = cur {
            let key = Rc::as_ptr(&node) as usize;
            let val = node.borrow().val;
            map.insert(key, Rc::new(RefCell::new(Node::new(val))));
            cur = node.borrow().next.clone();
        }

        cur = head.clone();

        while let Some(node) = cur {
            let key = Rc::as_ptr(&node) as usize;
            let clone = Rc::clone(&map[&key]);
            let next = node.borrow().next.as_ref().map(|n| Rc::clone(&map[&(Rc::as_ptr(n) as usize)]));
            let random = node.borrow().random.as_ref().map(|r| Rc::clone(&map[&(Rc::as_ptr(r) as usize)]));

            clone.borrow_mut().next = next;
            clone.borrow_mut().random = random;
            cur = node.borrow().next.clone();
        }

        head.map(|h| Rc::clone(&map[&(Rc::as_ptr(&h) as usize)]))
    }
}
```

## Dry Run

**Input:** `head = 7 -> 13 -> 11 -> 10 -> 1` with `random`: `7 -> null`, `13 -> 7`, `11 -> 1`, `10 -> 11`, `1 -> 7`.

```
Pass 1: map = {7: new7, 13: new13, 11: new11, 10: new10, 1: new1}

Pass 2 (wiring through the map):
  7:  next = map[13] = new13,  random = null
  13: next = map[11] = new11,  random = map[7]  = new7
  11: next = map[10] = new10,  random = map[1]  = new1
  10: next = map[1]  = new1,   random = map[11] = new11
  1:  next = null,             random = map[7]  = new7

Output: parallel list where every next and random pointer references a cloned node
```

Node `11` points forward to node `1` via `random`. Because Pass 1 allocates `new1` before Pass 2 begins, `map[1]` is already present when wiring `new11.random`. Missing targets (`null`) map directly to `null`.

## Complexity

**Time.** Two linear passes over the list:

$$
T(n) = O(n)
$$

**Space.** The `original -> clone` hash map stores $n$ entries:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Clone Graph ([6.2](../ch06-graphs/clone-graph.md)):** Applies the identical allocate-and-memoize strategy to arbitrary directed or undirected graphs.
- **Space-constrained follow-up:** Achieving $O(1)$ auxiliary space uses the interleaved-node technique: insert each clone immediately after its original, assign `clone.random = old.random.next`, and unweave the two chains. The hash-map formulation is easier to verify and leaves the input unmodified; the interleaving formulation is preferable when auxiliary memory is strictly bounded.
