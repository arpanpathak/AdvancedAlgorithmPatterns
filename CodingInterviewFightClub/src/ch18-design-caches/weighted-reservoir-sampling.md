# 18.8 Weighted Reservoir Sampling (A-Res)

> **Source:** the *Coding Interview Fight Club* notes (Weighted Stream Sampling for Recommendation Training); the repo's `probability/ReservoirSampling.kt` covers the unweighted case
> **Pattern:** randomized keys + min-heap of size k · **Core page**

## The Problem

Given an unbounded online stream of items `(item, weight)` where each item carries a strictly positive integer weight $w_i > 0$, implement `weightedReservoirSample(stream, k)` to maintain a fixed-size reservoir of `k` distinct items sampled **without replacement** such that every item's inclusion probability is proportional to its weight:

- `weightedReservoirSample(stream, k)`: processes each `(item, weight)` event in a single pass without knowing the total stream length $N$ or total weight $\sum w_i$ in advance, and returns the `k` sampled item names (or all $N$ items if $N \le k$).

- Constraints: $k \ge 1$; $w_i > 0$; $O(\log k)$ time per incoming event and $O(k)$ auxiliary space regardless of stream length $N$.

## Examples

### Example 1 (High-Weight Events Displacing Low-Weight Scrolls, `k = 2`)

- **Input:**
  ```
  stream = [("Scroll_A", 1), ("Scroll_B", 1), ("CLICK_C", 100), ("Scroll_D", 1), ("Purchase_G", 500)]
  k = 2
  Representative uniform draws U_i = [0.42, 0.15, 0.30, 0.71, 0.25]
  ```
- **Output:** `["CLICK_C", "Purchase_G"]`
- **Explanation:** Under Algorithm A-Res, each item receives key $K_i = U_i^{1 / w_i}$. The first two events fill the size-`2` min-heap with `Scroll_B (0.1500)` at the root and `Scroll_A (0.4200)`. Next, `CLICK_C` computes $0.30^{1/100} \approx 0.9880 > 0.1500$, evicting `Scroll_B` and raising the heap root to `0.4200`. `Scroll_D` computes $0.71^{1/1} = 0.7100 > 0.4200$, evicting `Scroll_A` and raising the root to `0.7100`. Finally, `Purchase_G` computes $0.25^{1/500} \approx 0.9972 > 0.7100$, evicting `Scroll_D` and leaving `["CLICK_C", "Purchase_G"]` in the reservoir.

### Example 2 (Stream Shorter Than or Equal to Reservoir Size `k`)

- **Input:**
  ```
  stream = [("Ad_1", 10), ("Ad_2", 50)]
  k = 3
  ```
- **Output:** `["Ad_1", "Ad_2"]` (in heap order)
- **Explanation:** Because the stream terminates after `2` events and `reservoir.size < k` (`2 < 3`) holds for both arrivals, both `Ad_1` and `Ad_2` are admitted directly into the min-heap with zero evictions, returning all `2` items regardless of their random keys.

<figure>
<img src="../figures/ch18_weighted_reservoir_sampling.svg" alt="Weighted Reservoir Sampling (A-Res) diagram"/>
</figure>

## Intuition: Weight-Inflated Random Keys and a Size-$k$ Min-Heap

Consider a stream containing `Scroll` (weight `1`), `CLICK` (weight `100`), and `Purchase` (weight `500`) with reservoir size $k = 2$. Suppose both `Scroll` and `CLICK` happen to draw the exact same uniform random number `0.30` from `(0, 1)`. Raising each draw to the reciprocal of its weight gives `Scroll` a key of $0.30^{1/1} = 0.3000$, while `CLICK` receives $0.30^{1/100} \approx 0.9880$; even a modest draw of `0.25` for `Purchase` becomes $0.25^{1/500} \approx 0.9972$. Keeping only the $k = 2$ largest keys in a min-heap immediately evicts low-weight scrolls as soon as higher-key events arrive, without ever knowing how many events will follow.

For a stream of length $N$ with positive item weights $w_i > 0$, offline weighted sampling computes cumulative prefix weights over all $N$ items and draws binary-search probes in $O(N)$ space, which fails on unbounded streams where total weight $\sum w_i$ is unknown in advance. Unweighted reservoir sampling (Algorithm R) runs in $O(k)$ space, but its uniform replacement rule $k / i$ ignores item weights.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Algorithm A-Res** (Efraimidis and Spirakis) reduces online weighted sampling without replacement to a streaming top-$k$ problem. For each arriving item $i$ with positive weight $w_i$, draw an independent uniform random number $U_i \sim \text{Uniform}(0, 1)$ and assign the priority key $K_i = U_i^{1 / w_i}$, whose cumulative distribution at any threshold $x \in (0, 1)$ is $P(K_i \le x) = x^{w_i}$. Retaining the $k$ items with the largest keys in a size-$k$ min-heap guarantees exact weight-proportional selection in $O(k)$ space and $O(\log k)$ time per event.

</div>

For item $i$ with positive weight $w_i$ and independent uniform draw $U_i \in (0, 1)$, its randomized key $K_i$ is defined as:

$$
K_i = U_i^{1 / w_i}, \qquad U_i \in (0, 1)
$$

In the algorithm, this key serves as the admission score compared against the min-heap root: raising $U_i \in (0, 1)$ to the fractional exponent $1 / w_i$ concentrates $K_i$ **near $1$ as $w_i$ increases**, so a weight-100 event produces a key close to $1$ and evicts weaker entries from the heap root, whereas a weight-1 event retains a uniform key over $(0, 1)$.

The representative trace below shows a size-$2$ min-heap processing a weighted event stream:

| Stream Event | Weight $w_i$ | Sampled $U_i$ | Key $K_i = U_i^{1/w_i}$ | Heap Root Threshold | Reservoir Action |
|---|---|---|---|---|---|
| `Scroll_A` | `1` | `0.42` | `0.4200` | none | Fill: `[Scroll_A(0.4200)]` |
| `Scroll_B` | `1` | `0.15` | `0.1500` | `0.1500` | Fill: `[Scroll_B(0.1500), Scroll_A(0.4200)]` |
| `CLICK_C` | `100` | `0.30` | `0.9880` | `0.1500` | Evict `Scroll_B`, admit `CLICK_C` |
| `Scroll_D` | `1` | `0.71` | `0.7100` | `0.4200` | Evict `Scroll_A`, admit `Scroll_D` |
| `Purchase_G` | `500` | `0.25` | `0.9972` | `0.7100` | Evict `Scroll_D`, admit `Purchase_G` |

<div class="callout warn">
<span class="label">Numerical stability trap</span>

For very large weights ($w_i \ge 10^9$), $U_i^{1 / w_i}$ rounds to `1.0` in IEEE-754 double precision, causing spurious ties. Production pipelines avoid precision loss by comparing the strictly monotonic log-key $\ln(K_i) = \ln(U_i) / w_i \in (-\infty, 0)$, which preserves exact ordering without underflow toward `1.0`.

</div>

**Mathematical justification for $K_i = U_i^{1 / w_i}$:** For any threshold $x \in (0, 1)$, the cumulative distribution function of $K_i$ satisfies $P(K_i \le x) = P(U_i^{1 / w_i} \le x) = P(U_i \le x^{w_i}) = x^{w_i}$; differentiating with respect to $x$ yields the probability density function $f_i(x) = w_i x^{w_i - 1}$. Consequently, the probability that item $i$ attains the strictly largest key among a set of independent items equals $w_i / \sum_j w_j$, matching exact weighted sampling without replacement. In the implementation, this means comparing `key > reservoir.peek().key` and replacing the min-heap root is mathematically equivalent to drawing $k$ items sequentially without replacement in exact proportion to their weights.

**Relation to unweighted reservoir sampling:** Setting $w_i = 1$ for all items recovers uniform reservoir sampling (`probability/ReservoirSampling.kt`), which is classically implemented via Algorithm R by replacing a random slot in the reservoir with probability $k / \text{count}$.

## Approach 1: Full-Stream Buffering and Offline Weighted Selection

Collecting all $N$ stream elements in memory and executing weighted random selection once the stream terminates produces an exact sample, but requires $O(N)$ space and cannot operate on unbounded streams.

## Approach 2: Algorithm A-Res with a Size-$k$ Min-Heap (Optimal)

```kotlin
import java.util.*
import kotlin.math.pow

// The item, its assigned weight (W), and the calculated key (K)
data class WeightedEvent(val name: String, val weight: Int, val key: Double)

/**
 * Implements Weighted Reservoir Sampling (Algorithm A-Res).
 *
 * @param stream sequence of (item, weight) events
 * @param k      reservoir size
 * @return       the sampled items
 */
fun weightedReservoirSample(stream: Sequence<Pair<String, Int>>, k: Int): List<String> {
    // Min-heap: keeps the k items with the LARGEST keys; the top is the admission threshold
    val reservoir = PriorityQueue<WeightedEvent>(k) { a, b -> a.key.compareTo(b.key) }
    val random = Random()

    for ((item, weight) in stream) {
        // K_i = U_i ^ (1 / W_i) — weight-inflated random key
        val key = random.nextDouble().pow(1.0 / weight)

        if (reservoir.size < k) {
            reservoir.offer(WeightedEvent(item, weight, key))       // fill the reservoir
        } else {
            val leastDesirableEvent = reservoir.peek()              // smallest key in the reservoir
            if (key > leastDesirableEvent.key) {
                reservoir.poll()                                    // evict the weakest key
                reservoir.offer(WeightedEvent(item, weight, key))   // admit the stronger one
            }
        }
    }
    return reservoir.map { it.name }
}
```

```java
import java.util.*;

public class WeightedReservoirSampling {
    private record Event(String name, int weight, double key) {}

    /**
     * @param stream events as (item, weight)
     * @param k      reservoir size
     * @return       the sampled items
     */
    public List<String> sample(List<Map.Entry<String, Integer>> stream, int k) {
        PriorityQueue<Event> reservoir = new PriorityQueue<>(k, Comparator.comparingDouble(Event::key));
        Random random = new Random();

        for (Map.Entry<String, Integer> e : stream) {
            double key = Math.pow(random.nextDouble(), 1.0 / e.getValue());   // K_i = U^(1/w)

            if (reservoir.size() < k) {
                reservoir.offer(new Event(e.getKey(), e.getValue(), key));    // fill
            } else if (key > reservoir.peek().key()) {                        // beat the threshold
                reservoir.poll();                                             // evict the weakest
                reservoir.offer(new Event(e.getKey(), e.getValue(), key));    // admit
            }
        }

        return reservoir.stream().map(Event::name).toList();
    }
}
```

```cpp
#include <cmath>
#include <queue>
#include <random>
#include <string>
#include <vector>

class WeightedReservoirSampling {
    struct Event {
        std::string name;
        int weight;
        double key;
        bool operator>(const Event& o) const { return key > o.key; }
    };

public:
    /**
     * @param stream events as (item, weight)
     * @param k      reservoir size
     * @return       the sampled items
     */
    std::vector<std::string> sample(std::vector<std::pair<std::string, int>>& stream, int k) {
        std::priority_queue<Event, std::vector<Event>, std::greater<Event>> reservoir;
        std::random_device rd;
        std::mt19937 gen(rd());
        std::uniform_real_distribution<double> dist(0.0, 1.0);

        for (auto& [item, weight] : stream) {
            double key = std::pow(dist(gen), 1.0 / weight);    // K_i = U^(1/w)

            if ((int)reservoir.size() < k) {
                reservoir.push({item, weight, key});           // fill
            } else if (key > reservoir.top().key) {            // beat the threshold
                reservoir.pop();                               // evict the weakest
                reservoir.push({item, weight, key});           // admit
            }
        }

        std::vector<std::string> result;

        while (!reservoir.empty()) { result.push_back(reservoir.top().name); reservoir.pop(); }
        return result;
    }
};
```

```python
import heapq
import math
import random

def weighted_reservoir_sample(stream, k: int) -> list[str]:
    """
    @param stream: events as (item, weight)
    @param k:      reservoir size
    @return:       the sampled items
    """
    reservoir = []          # min-heap of (-key, item): keeps the k LARGEST keys

    for item, weight in stream:
        key = random.random() ** (1.0 / weight)      # K_i = U^(1/w)

        if len(reservoir) < k:
            heapq.heappush(reservoir, (-key, item))  # fill the reservoir
        elif key > -reservoir[0][0]:                 # beat the threshold (min key)
            heapq.heapreplace(reservoir, (-key, item))   # evict weakest, admit

    return [item for _, item in reservoir]
```

```rust
use std::cmp::Ordering;
use std::collections::BinaryHeap;

#[derive(PartialEq, Clone, Copy)]
struct Event<'a> { name: &'a str, weight: i32, key: f64 }

impl<'a> Eq for Event<'a> {}

impl<'a> PartialOrd for Event<'a> { fn partial_cmp(&self, o: &Self) -> Option<Ordering> { Some(self.cmp(o)) } }

impl<'a> Ord for Event<'a> {
    // Rust's BinaryHeap is max; invert so the SMALLEST key sits on top (min-heap behavior)
    fn cmp(&self, o: &Self) -> Ordering { o.key.partial_cmp(&self.key).unwrap() }
}

impl Solution {
    /// @param stream events as (item, weight)
    /// @param k      reservoir size
    /// @return       the sampled items
    pub fn weighted_reservoir_sample<'a>(stream: Vec<(&'a str, i32)>, k: usize) -> Vec<&'a str> {
        let mut reservoir: BinaryHeap<Event<'a>> = BinaryHeap::new();

        for (name, weight) in stream {
            let key = rand::random::<f64>().powf(1.0 / weight as f64);   // K_i = U^(1/w)

            if reservoir.len() < k {
                reservoir.push(Event { name, weight, key });             // fill
            } else if key > reservoir.peek().unwrap().key {              // beat the threshold
                reservoir.pop();                                         // evict the weakest
                reservoir.push(Event { name, weight, key });             // admit
            }
        }

        reservoir.iter().map(|e| e.name).collect()
    }
}
```

## Dry run

**Input:** the stream `Scroll_A(1), Scroll_B(1), CLICK_C(100), Scroll_D(1), CLICK_E(100), Scroll_F(1), Purchase_G(500)` with `k = 2`. (Because keys are stochastic, the trace illustrates the behavior of one representative execution.)

```
reservoir (min-heap of the 2 largest keys):

Scroll_A (w=1): key ~ U      -> reservoir = [Scroll_A]          (fill)
Scroll_B (w=1): key ~ U      -> reservoir = [Scroll_A, Scroll_B]
CLICK_C  (w=100): key ~ U^0.01 ≈ 0.9999 -> beats min (0.0034)  -> evict Scroll_B, admit CLICK_C
Scroll_D (w=1): key ~ 0.8872 -> beats min? yes vs 0.0034 -> evict Scroll_A... (random)
CLICK_E  (w=100): key ≈ 1.0 -> admitted
Purchase_G (w=500): key = U^0.002 ≈ 1.0 -> beats min -> admitted (evicts the weakest click)

Result: the high-weight events dominate; Scrolls almost never survive the threshold ✓
```

The weight-inflation effect is immediately visible: a weight-100 event generates $K = U^{0.01}$, which satisfies $P(K \ge 0.99) = 1 - 0.99^{100} \approx 0.634$, clearing almost any threshold established by a weight-1 event. By mapping weights into order statistics of $K_i$ and retaining the $k$ largest keys in a min-heap, the algorithm enforces exact weighted sampling in a single streaming pass.

## Complexity

**Time.** Each stream element computes one key and performs at most one heap eviction and insertion of cost $O(\log k)$:

$$
T(N) = O(N \log k)
$$

**Space.** Only the $k$ events currently residing in the reservoir heap are stored:

$$
S = O(k)
$$

## Variants & follow-ups

- **Unweighted Reservoir Sampling (`probability/ReservoirSampling.kt`):** Algorithm R, which replaces an existing slot with probability $k / \text{count}$ and represents the uniform $w_i = 1$ special case.
- **Random Pick With Weight ([1.14](../ch01-binary-search/random-pick-with-weight.md)):** Offline weighted sampling using prefix sums and binary search when the entire array of weights is known upfront.
- **Interview follow-up:** When asked why $K_i = U_i^{1 / w_i}$ yields weight-proportional selection probabilities, consider two independent items $i$ and $j$ with weights $w_i$ and $w_j$, where $K_i$ has density $f_i(x) = w_i x^{w_i - 1}$ and $K_j$ has cumulative distribution $P(K_j < x) = x^{w_j}$ over $x \in (0, 1)$. Integrating over all possible values $x$ of $K_i$ gives $P(K_i > K_j) = \int_0^1 P(K_j < x) f_i(x)\,dx = \int_0^1 x^{w_j} \cdot w_i x^{w_i - 1}\,dx = w_i / (w_i + w_j)$. In the algorithm, this pairwise dominance rule implies that whenever item $i$ competes against item $j$ for a reservoir slot, the min-heap retains item $i$ with probability $w_i / (w_i + w_j)$, and extending the integral across all stream elements confirms exact weighted random sampling without replacement. (For numerical stability with very large weights, implementations often work in log-space using $\ln(K_i) = \ln(U_i) / w_i$, which is strictly monotonic and avoids floating-point underflow toward $1.0$.)
