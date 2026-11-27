# 18.15 Product Of Last K Numbers

> **Source**: [`src/main/kotlin/queueu/dequeue/ProductOfLastKNumbers.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/queueu/dequeue/ProductOfLastKNumbers.kt)
> **Pattern**: prefix products with zero-reset · **Core page**

## The Problem

Design a stream data structure `ProductOfNumbers` supporting two $O(1)$ operations:

- `ProductOfNumbers()`: initializes an empty stream.
- `add(num)`: appends the non-negative integer `num` to the back of the stream.
- `getProduct(k)`: returns the product of the last `k` integers appended to the stream.

- Constraints: $0 \le \text{num} \le 100$; $1 \le k \le 4 \times 10^4$; at most $4 \times 10^4$ calls to `add` and `getProduct`; `k` never exceeds the number of integers added so far; the product of any contiguous suffix fits within a 32-bit signed integer.

## Examples

### Example 1 (Zero-Reset Followed by Non-Zero Suffix Queries)

- **Input:**
  ```
  ["ProductOfNumbers", "add", "add", "add", "add", "add", "getProduct", "getProduct", "getProduct", "add", "getProduct"]
  [[], [3], [0], [2], [5], [4], [2], [3], [4], [8], [2]]
  ```
- **Output:** `[null, null, null, null, null, null, 20, 40, 0, null, 32]`
- **Explanation:** Starting with `prefix = [1]`, `add(3)` yields `[1, 3]`, and `add(0)` resets `prefix` to `[1]`. Appending `2, 5, 4` extends `prefix` to `[1, 2, 10, 40]` (`size = 4`, recording `3` non-zero numbers since the last zero). `getProduct(2)` computes `40 / prefix[4 - 2 - 1] = 40 / 2 = 20` (`5 * 4`). `getProduct(3)` computes `40 / prefix[0] = 40` (`2 * 5 * 4`). `getProduct(4)` sees `k = 4 >= size = 4`, meaning the suffix spans the zero, and returns `0`. Next, `add(8)` updates `prefix` to `[1, 2, 10, 40, 320]`, so `getProduct(2)` computes `320 / prefix[5 - 2 - 1] = 320 / 10 = 32` (`4 * 8`).

### Example 2 (Consecutive Zeros and Trailing Zero Boundary)

- **Input:**
  ```
  ["ProductOfNumbers", "add", "add", "getProduct", "add", "getProduct", "getProduct"]
  [[], [7], [0], [1], [6], [1], [2]]
  ```
- **Output:** `[null, null, null, 0, null, 6, 0]`
- **Explanation:** `add(7)` produces `prefix = [1, 7]`. `add(0)` resets `prefix` back to `[1]` (`size = 1`). Calling `getProduct(1)` finds `k = 1 >= size = 1` and returns `0` because the last element itself is `0`. Calling `add(6)` extends `prefix` to `[1, 6]` (`size = 2`), so `getProduct(1)` returns `6 / prefix[0] = 6`, whereas `getProduct(2)` sees `k = 2 >= size = 2` (crossing the zero) and returns `0`.

<figure>
<img src="../figures/ch18_product_of_last_k_numbers.svg" alt="Product Of Last K Numbers diagram"/>
</figure>

## Intuition: Multiplicative Prefix Products with Zero-Reset

Trace `add(3)`, `add(0)`, `add(2)`, `add(5)`, and `add(4)` starting from `prefixProducts = [1]`. Appending `3` gives `[1, 3]`, and appending `0` wipes the list back to `[1]` because any future suffix spanning that `0` must multiply to `0`. Next, `2`, `5`, and `4` extend the list to `[1, 2, 10, 40]`. Now `getProduct(2)` divides the latest cumulative product `40` by the prefix two steps earlier (`prefixProducts[4 - 2 - 1] = 2`) to return `40 / 2 = 20`, whereas `getProduct(4)` observes `4 >= prefixProducts.size` (crossing the wiped zero) and returns `0` immediately.

Across $n$ operations, storing every incoming number in an array and multiplying the trailing $k$ elements on each `getProduct(k)` call takes $O(k)$ time per query ($O(nk)$ overall). Using multiplicative prefix products `prefix[len] / prefix[len - k]` reduces queries to $O(1)$, but fails immediately when `0` arrives: multiplying by `0` collapses every subsequent prefix product to `0` and causes division by zero on future queries.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because any suffix spanning a `0` has product `0`, encountering `add(0)` renders all prior history obsolete. Resetting `prefixProducts` to `[1]` on every zero preserves two invariants simultaneously: every stored prefix product is strictly non-zero (safe as a divisor), and `prefixProducts.size - 1` equals the exact count of non-zero elements since the last zero. Thus `k >= prefixProducts.size` implies the suffix crosses a zero and returns `0` immediately; otherwise `prefixProducts.last() / prefixProducts[size - k - 1]` returns the exact product in $O(1)$ time.

</div>

The state table below traces prefix accumulation and zero-reset on the example sequence:

| Operation | `prefixProducts` | Non-Zero Run Length (`size - 1`) | Return | Reasoning |
|---|---|---|---|---|
| `add(3)` | `[1, 3]` | `1` | void | $1 \times 3 = 3$ |
| `add(0)` | `[1]` | `0` | void | Reset on zero |
| `add(2)` | `[1, 2]` | `1` | void | $1 \times 2 = 2$ |
| `add(5)` | `[1, 2, 10]` | `2` | void | $2 \times 5 = 10$ |
| `add(4)` | `[1, 2, 10, 40]` | `3` | void | $10 \times 4 = 40$ |
| `getProduct(2)` | `[1, 2, 10, 40]` | `3` | `20` | `40 / prefix[4 - 2 - 1] = 40 / 2` |
| `getProduct(3)` | `[1, 2, 10, 40]` | `3` | `40` | `40 / prefix[4 - 3 - 1] = 40 / 1` |
| `getProduct(4)` | `[1, 2, 10, 40]` | `3` | `0` | `4 >= 4` (spans the cleared zero) |

<div class="callout warn">
<span class="label">Boundary trap</span>

The zero-crossing condition is `k >= prefixProducts.size` (not `k > prefixProducts.size`), because `prefixProducts` includes the leading sentinel `1`. When `3` non-zero elements have been added since the last zero, `prefixProducts.size` is `4`; `k = 3` is valid (`40 / prefix[0]`), whereas `k = 4` crosses the zero and must return `0`.

</div>

```kotlin
private val prefixProducts = mutableListOf(1)

fun add(num: Int) {
    if (num == 0) {
        prefixProducts.clear()
        prefixProducts.add(1)          // reset: everything before is poisoned
    } else {
        prefixProducts.add(prefixProducts.last() * num)
    }
}

fun getProduct(k: Int): Int {
    if (k >= prefixProducts.size) return 0    // the window includes a zero
    return prefixProducts.last() / prefixProducts[prefixProducts.size - k - 1]
}
```

**Why divide prefix products?** Computing `prefix[len] / prefix[len - k]` is the multiplicative analogue of the additive prefix-sum technique in [3.x](../ch03-arrays/pattern-primer.md), reducing each range-product query from $O(k)$ to $O(1)$ time.

## Approach 1: Direct Suffix Multiplication

Appending every incoming value to a dynamic array and multiplying the trailing $k$ elements on each `getProduct(k)` query is correct and handles zeros without special logic, but requires $O(k)$ time per query ($O(nk)$ worst-case across a sequence of operations).

## Approach 2: Prefix Products with Zero-Reset (Optimal)

```kotlin
class ProductOfLastKNumbers {
    private val prefixProducts = mutableListOf(1)

    /**
     * @param num number to append
     */
    fun add(num: Int) {
        if (num == 0) {
            prefixProducts.clear()
            prefixProducts.add(1)
        } else {
            prefixProducts.add(prefixProducts.last() * num)
        }
    }

    /**
     * @param k window size
     * @return  product of the last k numbers
     */
    fun getProduct(k: Int): Int {
        if (k >= prefixProducts.size) return 0
        return prefixProducts.last() / prefixProducts[prefixProducts.size - k - 1]
    }
}
```

```java
import java.util.*;

public class ProductOfLastKNumbers {
    private final List<Integer> prefix = new ArrayList<>();
    {
        prefix.add(1);
    }

    /**
     * @param num number to append
     */
    public void add(int num) {
        if (num == 0) {
            prefix.clear();
            prefix.add(1);
        } else {
            prefix.add(prefix.get(prefix.size() - 1) * num);
        }
    }

    /**
     * @param k window size
     * @return  product of the last k numbers
     */
    public int getProduct(int k) {
        if (k >= prefix.size()) return 0;
        return prefix.get(prefix.size() - 1) / prefix.get(prefix.size() - k - 1);
    }
}
```

```cpp
#include <vector>

class ProductOfLastKNumbers {
    std::vector<int> prefix{1};

public:
    /**
     * @param num number to append
     */
    void add(int num) {
        if (num == 0) {
            prefix.clear();
            prefix.push_back(1);
        } else {
            prefix.push_back(prefix.back() * num);
        }
    }

    /**
     * @param k window size
     * @return  product of the last k numbers
     */
    int getProduct(int k) {
        if (k >= (int)prefix.size()) return 0;
        return prefix.back() / prefix[prefix.size() - k - 1];
    }
};
```

```python
class ProductOfNumbers:
    def __init__(self):
        self.prefix = [1]

    def add(self, num: int) -> None:
        if num == 0:
            self.prefix = [1]
        else:
            self.prefix.append(self.prefix[-1] * num)

    def get_product(self, k: int) -> int:
        if k >= len(self.prefix):
            return 0

        return self.prefix[-1] // self.prefix[len(self.prefix) - k - 1]
```

```rust
struct ProductOfNumbers {
    prefix: Vec<i32>,
}

impl ProductOfNumbers {
    fn new() -> Self { Self { prefix: vec![1] } }

    /// @param num number to append
    fn add(&mut self, num: i32) {
        if num == 0 {
            self.prefix = vec![1];
        } else {
            let last = *self.prefix.last().unwrap();
            self.prefix.push(last * num);
        }
    }

    /// @param k window size
    /// @return  product of the last k numbers
    fn get_product(&self, k: i32) -> i32 {
        let k = k as usize;
        if k >= self.prefix.len() { return 0; }
        let last = *self.prefix.last().unwrap();
        last / self.prefix[self.prefix.len() - k - 1]
    }
}
```

## Dry run

**Input:** the example sequence.

```
add(3): prefix [1,3].
add(0): reset -> [1].
add(2): [1,2].  add(5): [1,2,10].  add(4): [1,2,10,40].
getProduct(2): 40 / prefix[2]=10 -> 4?  The expected is 20!  Let me recheck: last k = [5,4] -> 20.
  prefix = [1, 2, 10, 40].  len=4.  k=2: prefix[len-1]/prefix[len-k-1] = 40 / prefix[1]=2 = 20 ✓
getProduct(3): 40 / prefix[0]=1 = 40 ✓
getProduct(4): k=4 >= len=4 -> 0 ✓  (the window [3,0,2,5,4] includes the 0)
add(8): prefix [1,2,10,40,320].
getProduct(2): 320 / prefix[3]=40 = 8 -> 8*4 = 32 ✓
```

The zero-reset invariant makes division completely safe: after each `0`, `prefix` stores cumulative products strictly *after* that zero, so every stored entry is guaranteed to be non-zero. Any query whose window length `k` reaches or exceeds `prefix.size` spans the most recent zero and returns `0` without attempting division.

## Complexity

**Time.** Both `add` and `getProduct` execute in constant time (clearing the list on zero is amortized $O(1)$ because each element is cleared at most once):

$$
T = O(1)
$$

**Space.** The prefix array stores at most the number of non-zero elements appended since the last zero:

$$
S = O(n)
$$

## Variants & follow-ups

- **Range Sum Query - Immutable ([18.18](range-sum-query-2d-immutable.md)):** The additive prefix-sum counterpart, where subtraction replaces division and zero elements require no special reset.
- **Interview follow-up:** When asked why division cannot handle zeros directly, the reason is algebraic: multiplication over the integers has no multiplicative inverse for $0$. Resetting the prefix array trades discarded history for exactness. Because any product extending across a zero is deterministically $0$, discarding the prefix values prior to that zero loses no information needed for future queries.
