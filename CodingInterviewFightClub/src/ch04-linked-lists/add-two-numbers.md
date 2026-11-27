# 4.7 Add Two Numbers

> **Source:** [`src/main/kotlin/linkedlist/AddTwoNumbers.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/linkedlist/AddTwoNumbers.kt)
> **Pattern:** Digit-wise addition with carry · **Core page**

## The Problem

Given two non-empty singly linked lists representing two non-negative integers stored in reverse digit order (the least-significant digit sits at the head; for example, `2 -> 4 -> 3` represents $342$), return their sum as a linked list in the same reverse digit order (`7 -> 0 -> 8` represents $807$). Neither input integer contains leading zeros, except for the number $0$ itself.

- **Constraints:** $1 \le n, m \le 100$; each node holds a single decimal digit in $[0, 9]$.

## Examples

**Example 1:**
- **Input:** `l1 = [2, 4, 3]`, `l2 = [5, 6, 4]`
- **Output:** `[7, 0, 8]`
- **Explanation:** List `l1` encodes $342$ and `l2` encodes $465$ in reverse digit order. Adding column by column from least-significant digit to most-significant digit gives: units $2 + 5 = 7$ (emit `7`, carry `0`), tens $4 + 6 = 10$ (emit `0`, carry `1`), and hundreds $3 + 4 + 1 = 8$ (emit `8`, carry `0`). The resulting list `[7, 0, 8]` represents $807 = 342 + 465$.

**Example 2:**
- **Input:** `l1 = [9, 9, 9, 9, 9, 9, 9]`, `l2 = [9, 9, 9, 9]`
- **Output:** `[8, 9, 9, 9, 0, 0, 0, 1]`
- **Explanation:** List `l1` encodes $9{,}999{,}999$ and `l2` encodes $9{,}999$. Position $10^0$ gives $9 + 9 = 18$ (emit `8`, carry `1`); positions $10^1$ through $10^3$ each give $9 + 9 + 1 = 19$ (emit `9`, carry `1`); positions $10^4$ through $10^6$ treat exhausted `l2` as $0$ and give $9 + 0 + 1 = 10$ (emit `0`, carry `1`); finally, the remaining carry `1` appends a new most-significant node `1`. Reading `[8, 9, 9, 9, 0, 0, 0, 1]` in reverse order gives $10{,}009{,}998 = 9{,}999{,}999 + 9{,}999$.

<figure>
<img src="../figures/ch04_add_two_numbers.svg" alt="Add Two Numbers diagram"/>
</figure>

## Intuition: Single-Pass Digit-Wise Addition

Consider adding `l1 = [2, 4, 3]` ($342$) and `l2 = [5, 6, 4]` ($465$). Because the least-significant digits sit at the heads (`2` and `5`), walking both lists forward mirrors elementary column addition from right to left: `2 + 5 = 7` emits `7` with carry `0`; `4 + 6 = 10` emits `0` and carries `1` into the next column; `3 + 4 + 1 = 8` emits `8` with carry `0`, producing `[7, 0, 8]` ($807$).

A baseline that decodes both linked lists into fixed-width integers (`Int` or 64-bit `Long`), adds them, and reconstructs the output list fails immediately under the problem constraints: a list of up to $100$ nodes encodes integers up to $10^{100} - 1$, far exceeding 64-bit integer capacity ($< 2 \times 10^{19}$). Arbitrary-precision addition must therefore operate directly on the linked-list digits.

In this **least-significant-first** (little-endian) layout, the $0$-based offset $k$ from `head` corresponds to the $10^k$ place value (units at $k = 0$, tens at $k = 1$, hundreds at $k = 2$). Carry propagation flows strictly forward in lockstep with the list pointers:

```
carry = 0
dummy = ListNode(0)
while l1 or l2 or carry:
    sum = (l1.val if l1 else 0) + (l2.val if l2 else 0) + carry
    next.val = sum % 10
    carry = sum / 10
    advance any non-null list pointer
```

**Loop invariant and carry bound.** Let $k \ge 0$ denote the number of completed iterations. At step $k$, the chain rooted at `dummy.next` holds the exact low-order $k$ digits of the sum, and `carry` holds the carry entering position $10^k$. Because each input digit lies in $[0, 9]$ and the incoming carry lies in $\{0, 1\}$, the column sum satisfies:

$$
0 \le d_1 + d_2 + c_{\text{in}} \le 9 + 9 + 1 = 19
$$

where $d_1$ and $d_2$ are the current digits of `l1` and `l2` (or $0$ if a list is exhausted) and $c_{\text{in}}$ is the incoming carry. Physically, this upper bound of $19$ guarantees that each iteration emits `sum % 10` as one new node and updates `carry` to either `0` or `1` (`sum / 10`, equivalently `if (sum > 9) 1 else 0`). Allocating a sentinel `dummy` head allows `ptr.next = ...` to append every output digit uniformly without branching on the first node, matching the sentinel pattern in [4.3](merge-two-sorted-lists.md) and [18.1](../ch18-design-caches/lru-cache.md).

<div class="callout keyidea">
<span class="label">Key idea</span>

Little-endian digit storage aligns carry propagation with forward pointer traversal. Treating exhausted lists as implicit zero digits and maintaining a binary `carry` in `{0, 1}` computes arbitrarily large sums in a single $O(\max(n, m))$ pass with zero integer overflow.

</div>

<div class="callout warn">
<span class="label">Trailing Carry and Unequal Lengths</span>

When both input lists terminate while `carry == 1` (for example, `999 + 1 = 1000`), omitting the final carry check drops the most-significant `1` digit. Likewise, when one list is shorter than the other, the loop must continue until both `n1` and `n2` are `null`, substituting `0` for the exhausted operand.

</div>

### State Progression

Tracing `l1 = [2, 4, 3]` ($342$) and `l2 = [5, 6, 4]` ($465$):

| Position ($10^k$) | `n1.val` | `n2.val` | Incoming `carry` | `sum` | Emitted Digit (`sum % 10`) | Outgoing `carry` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| $10^0$ (units) | `2` | `5` | `0` | `7` | `7` | `0` |
| $10^1$ (tens) | `4` | `6` | `0` | `10` | `0` | `1` |
| $10^2$ (hundreds) | `3` | `4` | `1` | `8` | `8` | `0` |
| End | `null` | `null` | `0` | `-` | Terminate (`carry == 0`) | `0` |

The emitted list `[7, 0, 8]` represents $807 = 342 + 465$.

## Approach 1: Integer Conversion (Overflow Risk)

Converting both lists into fixed-width integers (such as 64-bit `Long`), summing them, and emitting digits fails for lists of up to $100$ digits because $10^{100}$ exceeds 64-bit integer capacity.

## Approach 2: Digit-Wise Addition with Carry (Optimal)

```kotlin
class ListNode(var `val`: Int) {
    var next: ListNode? = null
}

class AddTwoNumbers {
    /**
     * @param l1 first number (reversed digits)
     * @param l2 second number (reversed digits)
     * @return   the sum (reversed digits)
     */
    fun addTwoNumbers(l1: ListNode?, l2: ListNode?): ListNode? {
        var carry = 0
        val head = ListNode(0)               // dummy head
        var ptr = head
        var (n1, n2) = Pair(l1, l2)

        while (n1 != null || n2 != null) {
            val sum = (n1?.`val` ?: 0) + (n2?.`val` ?: 0) + carry
            ptr.next = ListNode(sum % 10)
            ptr = ptr.next!!

            carry = if (sum > 9) 1 else 0

            if (n1 != null) n1 = n1.next
            if (n2 != null) n2 = n2.next
        }

        if (carry > 0) {                     // the final carry gets its own node
            ptr.next = ListNode(carry)
        }
        return head.next
    }
}
```

```java
public class AddTwoNumbers {
    /**
     * @param l1 first number (reversed digits)
     * @param l2 second number (reversed digits)
     * @return   the sum (reversed digits)
     */
    public ListNode addTwoNumbers(ListNode l1, ListNode l2) {
        ListNode head = new ListNode(0), ptr = head;   // dummy head
        int carry = 0;

        while (l1 != null || l2 != null) {
            int sum = (l1 == null ? 0 : l1.val) + (l2 == null ? 0 : l2.val) + carry;
            ptr.next = new ListNode(sum % 10);
            ptr = ptr.next;
            carry = sum / 10;

            if (l1 != null) l1 = l1.next;
            if (l2 != null) l2 = l2.next;
        }

        if (carry > 0) ptr.next = new ListNode(carry);   // final carry node
        return head.next;
    }
}
```

```cpp
class AddTwoNumbers {
public:
    /**
     * @param l1 first number (reversed digits)
     * @param l2 second number (reversed digits)
     * @return   the sum (reversed digits)
     */
    ListNode* addTwoNumbers(ListNode* l1, ListNode* l2) {
        ListNode* head = new ListNode(0);     // dummy head
        ListNode* ptr = head;
        int carry = 0;

        while (l1 || l2) {
            int sum = (l1 ? l1->val : 0) + (l2 ? l2->val : 0) + carry;
            ptr->next = new ListNode(sum % 10);
            ptr = ptr->next;
            carry = sum / 10;

            if (l1) l1 = l1->next;
            if (l2) l2 = l2->next;
        }

        if (carry) ptr->next = new ListNode(carry);   // final carry node
        return head->next;
    }
};
```

```python
def add_two_numbers(l1: Optional["ListNode"], l2: Optional["ListNode"]) -> Optional["ListNode"]:
    """
    @param l1: first number (reversed digits)
    @param l2: second number (reversed digits)
    @return:   the sum (reversed digits)
    """
    head = ListNode(0)           # dummy head
    ptr = head
    carry = 0

    while l1 or l2:
        sum_ = (l1.val if l1 else 0) + (l2.val if l2 else 0) + carry
        ptr.next = ListNode(sum_ % 10)
        ptr = ptr.next
        carry = sum_ // 10

        if l1: l1 = l1.next
        if l2: l2 = l2.next

    if carry:                    # final carry node
        ptr.next = ListNode(carry)

    return head.next
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
}

struct ListArena {
    nodes: Vec<Node>,
}

impl ListArena {
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next: None });
        idx
    }

    fn add_two_numbers(
        &mut self,
        mut n1: Option<NodeIndex>,
        mut n2: Option<NodeIndex>,
    ) -> Option<NodeIndex> {
        let dummy = self.alloc(0);
        let mut tail = dummy;
        let mut carry = 0;

        while n1.is_some() || n2.is_some() || carry > 0 {
            let v1 = n1.map_or(0, |i| self.nodes[i].val);
            let v2 = n2.map_or(0, |i| self.nodes[i].val);
            let sum = v1 + v2 + carry;

            let next_idx = self.alloc(sum % 10);
            self.nodes[tail].next = Some(next_idx);
            tail = next_idx;
            carry = sum / 10;

            n1 = n1.and_then(|i| self.nodes[i].next);
            n2 = n2.and_then(|i| self.nodes[i].next);
        }

        self.nodes[dummy].next
    }
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param l1 first number (reversed digits)
    /// @param l2 second number (reversed digits)
    /// @return   the sum (reversed digits)
    pub fn add_two_numbers(
        l1: Option<Box<ListNode>>,
        l2: Option<Box<ListNode>>,
    ) -> Option<Box<ListNode>> {
        let mut dummy = Box::new(ListNode::new(0));
        let mut tail = &mut dummy;
        let (mut n1, mut n2) = (l1, l2);
        let mut carry = 0;

        while n1.is_some() || n2.is_some() || carry > 0 {
            let v1 = n1.as_ref().map_or(0, |n| n.val);
            let v2 = n2.as_ref().map_or(0, |n| n.val);
            let sum = v1 + v2 + carry;

            tail.next = Some(Box::new(ListNode::new(sum % 10)));
            tail = tail.next.as_mut().unwrap();
            carry = sum / 10;

            n1 = n1.and_then(|n| n.next);
            n2 = n2.and_then(|n| n.next);
        }

        dummy.next
    }
}
```

## Dry Run

**Input:** `l1 = [2,4,3]`, `l2 = [5,6,4]` ($342 + 465$).

```
carry = 0
n1 = 2, n2 = 5: sum = 2 + 5 + 0 = 7  -> emit 7, carry = 0
n1 = 4, n2 = 6: sum = 4 + 6 + 0 = 10 -> emit 0, carry = 1
n1 = 3, n2 = 4: sum = 3 + 4 + 1 = 8  -> emit 8, carry = 0
both lists exhausted, carry = 0 -> terminate

Output: [7,0,8]  (807 = 342 + 465)
```

At the tens position, $4 + 6 = 10$ emits $0$ and propagates a carry of $1$ into the hundreds place. For $9999 + 1$, the loop emits four `0` nodes and the trailing carry branch appends a final `1`, producing `[0,0,0,0,1]` ($10000$).

## Complexity

**Time.** One pass over the longer input list:

$$
T(n, m) = O(\max(n, m))
$$

**Space.** The output list requires $O(\max(n, m))$ space; auxiliary working space is $O(1)$:

$$
S(n, m) = O(\max(n, m))
$$

## Variants and Follow-Ups

- **Add Two Numbers II:** When digits are stored in forward (most-significant first) order, either reverse both lists or push their digits onto two stacks before running the same carry loop.
- **Multiply Strings (`math/MultiplyStrings.kt`):** Performs digit-wise multiplication by accumulating partial products into an array of length $n + m$.
- **Design rationale:** Standard addition propagates carries from least-significant to most-significant digit. Reversed linked lists align carry propagation with forward pointer traversal, eliminating the need for an auxiliary stack.
