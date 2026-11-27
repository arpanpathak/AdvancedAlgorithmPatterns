# QuadTree Spatial Place Finding

> **Source:** [`src/main/kotlin/geo/quadtree/QuadTreeUsagePlaceFinding.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/geo/quadtree/QuadTreeUsagePlaceFinding.kt) (with core spatial index in [`src/main/kotlin/geo/quadtree/QuadTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/geo/quadtree/QuadTree.kt))
> **Pattern:** 2D hierarchical space partitioning (QuadTree) with bounding-box pruning and expanding-window $k$-NN · **Core page**

## The Problem

Design a 2D spatial index supporting location-based place finding over a bounded map region centered at `(cx, cy)` with dimensions `width x height` and per-leaf node capacity `C`:

1. `addPlace(place)`: insert a geographic `Place(id, name, location, type)` into the spatial index.
2. `findInRange(range)`: return all places whose coordinates `(x, y)` lie inside an axis-aligned `BoundingBox(center, halfWidth, halfHeight)`.
3. `findNearestNeighbors(location, k, filter)`: return up to `k` places matching `filter` sorted by ascending Euclidean distance from `location`.
4. `findNearestByType(location, type, k)`: specialization returning the `k` nearest places of a given `PlaceType`.

- Constraints: coordinates are finite 64-bit floating-point values `(x, y)` within the root bounding box; leaf capacity $C \ge 1$ (default $C = 4$).

## Examples

```
Map: 20 x 20 km centered at (0.0, 0.0), leaf capacity = 4
Places inserted: 11 sample places (restaurants, gas stations, hotels, hospital, park)

Example 1:
Input:  findNearestByType(location = (0.5, 0.3), type = RESTAURANT, k = 3)
Output:
  1. Pizza Palace at (0.8, 0.4)  - 0.32 km away
  2. Taco Town    at (0.3, 1.1)  - 0.82 km away
  3. Burger Barn  at (1.2, -0.3) - 0.92 km away
Explanation:
- Expanding a square query window around (0.5, 0.3) collects candidate restaurants, filters by type RESTAURANT, and computes Euclidean distances:
  sqrt((0.8 - 0.5)^2 + (0.4 - 0.3)^2) = sqrt(0.10) ~= 0.32 km (Pizza Palace),
  sqrt((0.3 - 0.5)^2 + (1.1 - 0.3)^2) = sqrt(0.68) ~= 0.82 km (Taco Town),
  sqrt((1.2 - 0.5)^2 + (-0.3 - 0.3)^2) = sqrt(0.85) ~= 0.92 km (Burger Barn).
- Sorting by ascending distance returns these 3 nearest restaurants.

Example 2:
Input:  findInRange(BoundingBox(center = (0.5, 0.3), halfWidth = 2.0, halfHeight = 2.0))
Output: all inserted places with x in [-1.5, 2.5] and y in [-1.7, 2.3]
Explanation:
- The query bounding box spans [0.5 - 2.0, 0.5 + 2.0] = [-1.5, 2.5] along x and [0.3 - 2.0, 0.3 + 2.0] = [-1.7, 2.3] along y.
- Traversal descends only into quadrants whose bounding boxes intersect this rectangle, pruning disjoint quadrants in O(1) time.
```

<figure>
<img src="../figures/ch05_quadtree_spatial_place_finding.svg" alt="QuadTree Spatial Place Finding diagram"/>
</figure>

## Intuition

Consider a 20 km by 20 km city map holding 11 places with a leaf capacity of `4`. The first 4 places (`Pizza Palace`, `Burger Barn`, `Sushi Spot`, `Taco Town`) sit directly inside the root cell. When the 5th place (`Shell Station`) arrives, the root exceeds capacity `4` and splits into four equal 10 km by 10 km quadrants (NW, NE, SW, SE), redistributing its 4 stored places plus the new one into their matching child quadrants. Later, when a user at `(0.5, 0.3)` queries a 4 km by 4 km box (`halfWidth = 2.0, halfHeight = 2.0`), any quadrant whose bounding box does not overlap the query box is pruned in a single $O(1)$ intersection test, skipping thousands of distant points on large maps.

**Why the baseline fails.** Scanning a flat list of $n$ places and computing Euclidean distance for every entry costs $\Theta(n)$ per range query and $\Theta(n \log n)$ per $k$-nearest-neighbor query. In a location service with millions of points of interest, linear scans cannot satisfy interactive query latency.

**Formal spatial invariant.** Each `QuadNode` $u$ owns an axis-aligned rectangle $B(u) = [x_1, x_2] \times [y_1, y_2]$ centered at $(c_x, c_y)$ with half-extents $(w, h)$. Every node satisfies one of two mutually exclusive states:

1. **Leaf state (`divided == false`):** $u$ stores at most $C$ places, all contained in $B(u)$.
2. **Internal state (`divided == true`):** $u$ stores zero places directly and partitions $B(u)$ into four congruent child quadrants with half-extents $(w/2, h/2)$ centered at $(c_x \pm w/2, c_y \pm h/2)$.

For a range query $Q$, two axis-aligned boxes $A$ and $B$ intersect if and only if they overlap along both axes:

$$
A \cap B \neq \emptyset \iff \neg(B.x_1 > A.x_2 \;\lor\; B.x_2 < A.x_1 \;\lor\; B.y_1 > A.y_2 \;\lor\; B.y_2 < A.y_1)
$$

Pruning any subtree $u$ where $B(u) \cap Q = \emptyset$ guarantees that every point inside $Q$ is visited while disjoint quadrants are never descended. For $k$-NN queries, exponentially doubling a square query window (`searchRadius *= 2`) retrieves a local candidate set around the user without scanning the full map, after which candidates are filtered and sorted by exact Euclidean distance.

<div class="callout keyidea">
<span class="label">Key idea</span>

Recursively split any spatial cell that exceeds capacity $C$ into four equal quadrants (NW, NE, SW, SE). Range queries prune entire subtrees with a single $O(1)$ axis-aligned bounding-box intersection test, and $k$-NN queries expand a square search window exponentially until at least $k$ matching candidates are collected.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Two subtle geometric hazards appear in QuadTree implementations. First, if more than $C$ distinct places share the exact same `(x, y)` coordinates, unbounded subdivision recurses infinitely until stack overflow; production QuadTrees enforce a maximum depth `maxDepth` beyond which a leaf stores all coincident points. Second, an expanding square window of half-width $r$ can capture points in the square's corners at Euclidean distance $\sqrt{2}\,r$ while missing closer points just outside the square's edges; expanding once more to the distance of the $k$-th candidate (or using a best-first priority queue over quadrants) guarantees exact Euclidean $k$-NN optimality.

</div>

**Step-by-step state progression** inserting the first 6 sample places (`capacity = 4`, root `[-10, 10] x [-10, 10]`):

| Step | Inserted Place | Location `(x, y)` | Action Taken | Active Leaf Counts |
| ---: | :--- | :--- | :--- | :--- |
| 1 | `Pizza Palace` | `(0.8, 0.4)` | Insert into root leaf | root: `1` |
| 2 | `Burger Barn` | `(1.2, -0.3)` | Insert into root leaf | root: `2` |
| 3 | `Sushi Spot` | `(-0.5, 0.7)` | Insert into root leaf | root: `3` |
| 4 | `Taco Town` | `(0.3, 1.1)` | Insert into root leaf (now full) | root: `4` |
| 5 | `Shell Station` | `(1.5, 0.6)` | Subdivide root into 4 quadrants; redistribute all 5 places | NE: `1`, SW: `1`, SE: `3`, NW: `0` |
| 6 | `BP Gas` | `(-0.8, -0.2)` | Descend into NW (`x <= 0, y <= 0`) | NW: `1`, NE: `1`, SW: `1`, SE: `3` |

## Approach 1: Linear Scan Over All Places

Store all places in a flat array. Range queries iterate over all $n$ places checking `range.contains(place.location)` in $\Theta(n)$ time, and $k$-NN queries compute all $n$ distances and sort or select the top $k$ in $\Theta(n \log k)$ time regardless of how small the query region is.

## Approach 2: Spatial QuadTree with Expanding-Window Search (Optimal)

```kotlin
fun main() {
    // Create a quad tree covering a 20x20 km area centered at coordinates (0,0)
    val mapCenter = Point(0.0, 0.0)
    val locationTree = LocationQuadTree(mapCenter, 20.0, 20.0, capacity = 4)

    // Generate sample places
    val samplePlaces = generateSamplePlaces()

    // Add places to the quad tree
    samplePlaces.forEach { place ->
        locationTree.addPlace(place)
    }

    println("=== Google Maps-like Location Services Demo ===\n")

    // Test user location
    val userLocation = Point(0.5, 0.3)
    println("User location: (${userLocation.x}, ${userLocation.y})")

    // Find nearest restaurants
    println("\n--- Nearest Restaurants ---")
    val nearestRestaurants = locationTree.findNearestByType(userLocation, PlaceType.RESTAURANT, 3)
    nearestRestaurants.forEachIndexed { index, place ->
        val distance = place.location.distanceTo(userLocation)
        println("${index + 1}. ${place.name} - ${"%.2f".format(distance)} km away")
    }

    // Find nearest gas stations
    println("\n--- Nearest Gas Stations ---")
    val nearestGasStations = locationTree.findNearestByType(userLocation, PlaceType.GAS_STATION, 2)
    nearestGasStations.forEachIndexed { index, place ->
        val distance = place.location.distanceTo(userLocation)
        println("${index + 1}. ${place.name} - ${"%.2f".format(distance)} km away")
    }

    // Find all places within 2km radius
    println("\n--- All Places within 2km Radius ---")
    val nearbyRange = BoundingBox(userLocation, 2.0, 2.0)
    val nearbyPlaces = locationTree.findInRange(nearbyRange)
    nearbyPlaces.forEach { place ->
        val distance = place.location.distanceTo(userLocation)
        println("${place.type}: ${place.name} - ${"%.2f".format(distance)} km")
    }

    // K-nearest neighbors of any type
    println("\n--- 5 Nearest Places (Any Type) ---")
    val nearestPlaces = locationTree.findNearestNeighbors(userLocation, 5)
    nearestPlaces.forEachIndexed { index, place ->
        val distance = place.location.distanceTo(userLocation)
        println("${index + 1}. ${place.type}: ${place.name} - ${"%.2f".format(distance)} km")
    }
}

private fun generateSamplePlaces(): List<Place> {
    return listOf(
        // Restaurants
        Place("r1", "Pizza Palace", Point(0.8, 0.4), PlaceType.RESTAURANT),
        Place("r2", "Burger Barn", Point(1.2, -0.3), PlaceType.RESTAURANT),
        Place("r3", "Sushi Spot", Point(-0.5, 0.7), PlaceType.RESTAURANT),
        Place("r4", "Taco Town", Point(0.3, 1.1), PlaceType.RESTAURANT),

        // Gas Stations
        Place("g1", "Shell Station", Point(1.5, 0.6), PlaceType.GAS_STATION),
        Place("g2", "BP Gas", Point(-0.8, -0.2), PlaceType.GAS_STATION),
        Place("g3", "Exxon Mobile", Point(0.9, -0.9), PlaceType.GAS_STATION),

        // Hotels
        Place("h1", "Grand Hotel", Point(-1.2, 0.9), PlaceType.HOTEL),
        Place("h2", "Comfort Inn", Point(0.6, -1.3), PlaceType.HOTEL),

        // Hospitals
        Place("med1", "City Hospital", Point(-0.3, -0.8), PlaceType.HOSPITAL),

        // Parks
        Place("p1", "Central Park", Point(-1.5, -1.2), PlaceType.PARK)
    )
}
```

```java
import java.util.*;
import java.util.function.Predicate;

public class LocationQuadTree {
    public enum PlaceType { RESTAURANT, GAS_STATION, HOTEL, HOSPITAL, PARK }

    public record Point(double x, double y) {
        public double distanceTo(Point other) {
            return Math.hypot(x - other.x, y - other.y);
        }
    }

    public record Place(String id, String name, Point location, PlaceType type) {}

    public static class BoundingBox {
        final Point center;
        final double halfW, halfH;

        public BoundingBox(Point center, double halfW, double halfH) {
            this.center = center;
            this.halfW = halfW;
            this.halfH = halfH;
        }

        double x1() { return center.x() - halfW; }
        double x2() { return center.x() + halfW; }
        double y1() { return center.y() - halfH; }
        double y2() { return center.y() + halfH; }

        boolean contains(Point p) {
            return p.x() >= x1() && p.x() <= x2() && p.y() >= y1() && p.y() <= y2();
        }

        boolean intersects(BoundingBox other) {
            return !(other.x1() > x2() || other.x2() < x1() || other.y1() > y2() || other.y2() < y1());
        }
    }

    private static class QuadNode {
        final BoundingBox boundary;
        final int capacity;
        final List<Place> places = new ArrayList<>();
        boolean divided = false;
        QuadNode nw, ne, sw, se;

        QuadNode(BoundingBox boundary, int capacity) {
            this.boundary = boundary;
            this.capacity = capacity;
        }

        boolean insert(Place place) {
            if (!boundary.contains(place.location())) return false;
            if (!divided && places.size() < capacity) {
                places.add(place);
                return true;
            }
            if (!divided) subdivide();
            return nw.insert(place) || ne.insert(place) || sw.insert(place) || se.insert(place);
        }

        private void subdivide() {
            double hw = boundary.halfW / 2.0;
            double hh = boundary.halfH / 2.0;
            double cx = boundary.center.x();
            double cy = boundary.center.y();

            nw = new QuadNode(new BoundingBox(new Point(cx - hw, cy - hh), hw, hh), capacity);
            ne = new QuadNode(new BoundingBox(new Point(cx + hw, cy - hh), hw, hh), capacity);
            sw = new QuadNode(new BoundingBox(new Point(cx - hw, cy + hh), hw, hh), capacity);
            se = new QuadNode(new BoundingBox(new Point(cx + hw, cy + hh), hw, hh), capacity);
            divided = true;

            for (Place p : places) {
                if (!nw.insert(p) && !ne.insert(p) && !sw.insert(p)) {
                    se.insert(p);
                }
            }
            places.clear();
        }

        void query(BoundingBox range, List<Place> found) {
            if (!boundary.intersects(range)) return;
            if (divided) {
                nw.query(range, found);
                ne.query(range, found);
                sw.query(range, found);
                se.query(range, found);
            } else {
                for (Place p : places) {
                    if (range.contains(p.location())) found.add(p);
                }
            }
        }
    }

    private final QuadNode root;

    public LocationQuadTree(Point center, double width, double height, int capacity) {
        this.root = new QuadNode(new BoundingBox(center, width / 2.0, height / 2.0), capacity);
    }

    public boolean addPlace(Place place) { return root.insert(place); }

    public List<Place> findInRange(BoundingBox range) {
        List<Place> found = new ArrayList<>();
        root.query(range, found);
        return found;
    }

    public List<Place> findNearestNeighbors(Point location, int k, Predicate<Place> filter) {
        List<Place> candidates = new ArrayList<>();
        double radius = 0.1;

        while (candidates.size() < k && radius < 10.0) {
            List<Place> inBox = findInRange(new BoundingBox(location, radius, radius));
            candidates.clear();

            for (Place p : inBox) {
                if (filter.test(p)) candidates.add(p);
            }
            radius *= 2.0;
        }

        candidates.sort(Comparator.comparingDouble(p -> p.location().distanceTo(location)));
        return candidates.subList(0, Math.min(k, candidates.size()));
    }

    public List<Place> findNearestByType(Point location, PlaceType type, int k) {
        return findNearestNeighbors(location, k, p -> p.type() == type);
    }
}
```

```cpp
#include <algorithm>
#include <cmath>
#include <functional>
#include <memory>
#include <string>
#include <vector>

enum class PlaceType { Restaurant, GasStation, Hotel, Hospital, Park };

struct Point {
    double x;
    double y;

    double distanceTo(const Point& other) const {
        return std::hypot(x - other.x, y - other.y);
    }
};

struct Place {
    std::string id;
    std::string name;
    Point location;
    PlaceType type;
};

struct BoundingBox {
    Point center;
    double halfW;
    double halfH;

    double x1() const { return center.x - halfW; }
    double x2() const { return center.x + halfW; }
    double y1() const { return center.y - halfH; }
    double y2() const { return center.y + halfH; }

    bool contains(const Point& p) const {
        return p.x >= x1() && p.x <= x2() && p.y >= y1() && p.y <= y2();
    }

    bool intersects(const BoundingBox& other) const {
        return !(other.x1() > x2() || other.x2() < x1() || other.y1() > y2() || other.y2() < y1());
    }
};

class QuadNode {
    BoundingBox boundary;
    size_t capacity;
    std::vector<Place> places;
    bool divided = false;
    std::unique_ptr<QuadNode> nw, ne, sw, se;

    void subdivide() {
        double hw = boundary.halfW / 2.0;
        double hh = boundary.halfH / 2.0;
        double cx = boundary.center.x;
        double cy = boundary.center.y;

        nw = std::make_unique<QuadNode>(BoundingBox{{cx - hw, cy - hh}, hw, hh}, capacity);
        ne = std::make_unique<QuadNode>(BoundingBox{{cx + hw, cy - hh}, hw, hh}, capacity);
        sw = std::make_unique<QuadNode>(BoundingBox{{cx - hw, cy + hh}, hw, hh}, capacity);
        se = std::make_unique<QuadNode>(BoundingBox{{cx + hw, cy + hh}, hw, hh}, capacity);
        divided = true;

        for (const auto& p : places) {
            if (!nw->insert(p) && !ne->insert(p) && !sw->insert(p)) {
                se->insert(p);
            }
        }
        places.clear();
    }

public:
    QuadNode(BoundingBox box, size_t cap) : boundary(box), capacity(cap) {}

    bool insert(const Place& place) {
        if (!boundary.contains(place.location)) return false;
        if (!divided && places.size() < capacity) {
            places.push_back(place);
            return true;
        }
        if (!divided) subdivide();
        return nw->insert(place) || ne->insert(place) || sw->insert(place) || se->insert(place);
    }

    void query(const BoundingBox& range, std::vector<Place>& found) const {
        if (!boundary.intersects(range)) return;
        if (divided) {
            nw->query(range, found);
            ne->query(range, found);
            sw->query(range, found);
            se->query(range, found);
        } else {
            for (const auto& p : places) {
                if (range.contains(p.location)) found.push_back(p);
            }
        }
    }
};

class LocationQuadTree {
    QuadNode root;

public:
    LocationQuadTree(Point center, double width, double height, size_t capacity = 4)
        : root(BoundingBox{center, width / 2.0, height / 2.0}, capacity) {}

    bool addPlace(const Place& place) { return root.insert(place); }

    std::vector<Place> findInRange(const BoundingBox& range) const {
        std::vector<Place> found;
        root.query(range, found);
        return found;
    }

    std::vector<Place> findNearestNeighbors(
        const Point& location,
        size_t k,
        const std::function<bool(const Place&)>& filter = [](const Place&) { return true; }
    ) const {
        std::vector<Place> candidates;
        double radius = 0.1;

        while (candidates.size() < k && radius < 10.0) {
            auto inBox = findInRange(BoundingBox{location, radius, radius});
            candidates.clear();

            for (const auto& p : inBox) {
                if (filter(p)) candidates.push_back(p);
            }
            radius *= 2.0;
        }

        std::sort(candidates.begin(), candidates.end(), [&](const Place& a, const Place& b) {
            return a.location.distanceTo(location) < b.location.distanceTo(location);
        });
        if (candidates.size() > k) candidates.resize(k);
        return candidates;
    }

    std::vector<Place> findNearestByType(const Point& location, PlaceType type, size_t k = 5) const {
        return findNearestNeighbors(location, k, [type](const Place& p) { return p.type == type; });
    }
};
```

```python
from dataclasses import dataclass
from enum import Enum
import math
from typing import Callable, Optional

class PlaceType(Enum):
    RESTAURANT = "RESTAURANT"
    GAS_STATION = "GAS_STATION"
    HOTEL = "HOTEL"
    HOSPITAL = "HOSPITAL"
    PARK = "PARK"

@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def distance_to(self, other: "Point") -> float:
        return math.hypot(self.x - other.x, self.y - other.y)

@dataclass(frozen=True)
class Place:
    id: str
    name: str
    location: Point
    type: PlaceType

@dataclass(frozen=True)
class BoundingBox:
    center: Point
    half_w: float
    half_h: float

    @property
    def x1(self) -> float:
        return self.center.x - self.half_w

    @property
    def x2(self) -> float:
        return self.center.x + self.half_w

    @property
    def y1(self) -> float:
        return self.center.y - self.half_h

    @property
    def y2(self) -> float:
        return self.center.y + self.half_h

    def contains(self, point: Point) -> bool:
        return self.x1 <= point.x <= self.x2 and self.y1 <= point.y <= self.y2

    def intersects(self, other: "BoundingBox") -> bool:
        return not (
            other.x1 > self.x2
            or other.x2 < self.x1
            or other.y1 > self.y2
            or other.y2 < self.y1
        )

class QuadNode:
    def __init__(self, boundary: BoundingBox, capacity: int = 4) -> None:
        self.boundary = boundary
        self.capacity = capacity
        self.places: list[Place] = []
        self.divided = False
        self.children: list["QuadNode"] = []

    def insert(self, place: Place) -> bool:
        if not self.boundary.contains(place.location):
            return False
        if not self.divided and len(self.places) < self.capacity:
            self.places.append(place)
            return True
        if not self.divided:
            self._subdivide()

        return any(child.insert(place) for child in self.children)

    def _subdivide(self) -> None:
        hw = self.boundary.half_w / 2.0
        hh = self.boundary.half_h / 2.0
        cx, cy = self.boundary.center.x, self.boundary.center.y
        self.children = [
            QuadNode(BoundingBox(Point(cx - hw, cy - hh), hw, hh), self.capacity),
            QuadNode(BoundingBox(Point(cx + hw, cy - hh), hw, hh), self.capacity),
            QuadNode(BoundingBox(Point(cx - hw, cy + hh), hw, hh), self.capacity),
            QuadNode(BoundingBox(Point(cx + hw, cy + hh), hw, hh), self.capacity),
        ]
        self.divided = True

        for p in self.places:
            for child in self.children:
                if child.insert(p):
                    break
        self.places.clear()

    def query(self, box: BoundingBox, found: list[Place]) -> None:
        if not self.boundary.intersects(box):
            return
        if self.divided:
            for child in self.children:
                child.query(box, found)
        else:
            for p in self.places:
                if box.contains(p.location):
                    found.append(p)

class LocationQuadTree:
    def __init__(self, center: Point, width: float, height: float, capacity: int = 4) -> None:
        self.root = QuadNode(BoundingBox(center, width / 2.0, height / 2.0), capacity)

    def add_place(self, place: Place) -> bool:
        return self.root.insert(place)

    def find_in_range(self, box: BoundingBox) -> list[Place]:
        found: list[Place] = []
        self.root.query(box, found)
        return found

    def find_nearest_neighbors(
        self,
        location: Point,
        k: int,
        predicate: Optional[Callable[[Place], bool]] = None,
    ) -> list[Place]:
        check = predicate if predicate is not None else (lambda _: True)
        candidates: list[Place] = []
        radius = 0.1

        while len(candidates) < k and radius < 10.0:
            in_box = self.find_in_range(BoundingBox(location, radius, radius))
            candidates = [p for p in in_box if check(p)]
            radius *= 2.0

        candidates.sort(key=lambda p: p.location.distance_to(location))
        return candidates[:k]

    def find_nearest_by_type(self, location: Point, place_type: PlaceType, k: int = 5) -> list[Place]:
        return self.find_nearest_neighbors(location, k, lambda p: p.type == place_type)
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum PlaceType {
    Restaurant,
    GasStation,
    Hotel,
    Hospital,
    Park,
}

#[derive(Clone, Copy)]
pub struct Point {
    pub x: f64,
    pub y: f64,
}

impl Point {
    pub fn distance_to(self, other: Point) -> f64 {
        (self.x - other.x).hypot(self.y - other.y)
    }
}

#[derive(Clone)]
pub struct Place {
    pub id: String,
    pub name: String,
    pub location: Point,
    pub place_type: PlaceType,
}

#[derive(Clone, Copy)]
pub struct BoundingBox {
    pub center: Point,
    pub half_w: f64,
    pub half_h: f64,
}

impl BoundingBox {
    fn contains(self, p: Point) -> bool {
        p.x >= self.center.x - self.half_w
            && p.x <= self.center.x + self.half_w
            && p.y >= self.center.y - self.half_h
            && p.y <= self.center.y + self.half_h
    }

    fn intersects(self, other: BoundingBox) -> bool {
        !(other.center.x - other.half_w > self.center.x + self.half_w
            || other.center.x + other.half_w < self.center.x - self.half_w
            || other.center.y - other.half_h > self.center.y + self.half_h
            || other.center.y + other.half_h < self.center.y - self.half_h)
    }
}

struct QuadNode {
    boundary: BoundingBox,
    places: Vec<Place>,
    children: Option<[NodeIndex; 4]>,
}

pub struct LocationQuadTree {
    nodes: Vec<QuadNode>,
    capacity: usize,
}

impl LocationQuadTree {
    pub fn new(center: Point, width: f64, height: f64, capacity: usize) -> Self {
        let root = QuadNode {
            boundary: BoundingBox {
                center,
                half_w: width / 2.0,
                half_h: height / 2.0,
            },
            places: Vec::with_capacity(capacity),
            children: None,
        };
        Self {
            nodes: vec![root],
            capacity,
        }
    }

    pub fn add_place(&mut self, place: Place) -> bool {
        self.insert(0, place)
    }

    fn insert(&mut self, idx: NodeIndex, place: Place) -> bool {
        if !self.nodes[idx].boundary.contains(place.location) {
            return false;
        }

        if self.nodes[idx].children.is_none() && self.nodes[idx].places.len() < self.capacity {
            self.nodes[idx].places.push(place);
            return true;
        }

        if self.nodes[idx].children.is_none() {
            self.subdivide(idx);
        }

        let Some(children) = self.nodes[idx].children else {
            return false;
        };

        for child in children {
            if self.insert(child, place.clone()) {
                return true;
            }
        }

        false
    }

    fn subdivide(&mut self, idx: NodeIndex) {
        let b = self.nodes[idx].boundary;
        let hw = b.half_w / 2.0;
        let hh = b.half_h / 2.0;
        let offsets = [(-hw, -hh), (hw, -hh), (-hw, hh), (hw, hh)];

        let base = self.nodes.len();

        for (dx, dy) in offsets {
            self.nodes.push(QuadNode {
                boundary: BoundingBox {
                    center: Point {
                        x: b.center.x + dx,
                        y: b.center.y + dy,
                    },
                    half_w: hw,
                    half_h: hh,
                },
                places: Vec::with_capacity(self.capacity),
                children: None,
            });
        }

        let children = [base, base + 1, base + 2, base + 3];
        self.nodes[idx].children = Some(children);

        let existing = std::mem::take(&mut self.nodes[idx].places);

        for place in existing {
            for child in children {
                if self.insert(child, place.clone()) {
                    break;
                }
            }
        }
    }

    pub fn find_in_range(&self, range: BoundingBox) -> Vec<Place> {
        let mut found = Vec::new();
        self.query(0, range, &mut found);
        found
    }

    fn query(&self, idx: NodeIndex, range: BoundingBox, found: &mut Vec<Place>) {
        let node = &self.nodes[idx];
        if !node.boundary.intersects(range) {
            return;
        }

        if let Some(children) = node.children {
            for child in children {
                self.query(child, range, found);
            }
        } else {
            for place in &node.places {
                if range.contains(place.location) {
                    found.push(place.clone());
                }
            }
        }
    }

    pub fn find_nearest_neighbors<F>(&self, location: Point, k: usize, filter: F) -> Vec<Place>
    where
        F: Fn(&Place) -> bool,
    {
        let mut candidates = Vec::new();
        let mut radius = 0.1_f64;

        while candidates.len() < k && radius < 10.0 {
            let range = BoundingBox {
                center: location,
                half_w: radius,
                half_h: radius,
            };
            candidates = self
                .find_in_range(range)
                .into_iter()
                .filter(|p| filter(p))
                .collect();
            radius *= 2.0;
        }

        candidates.sort_by(|a, b| {
            let da = a.location.distance_to(location);
            let db = b.location.distance_to(location);
            da.total_cmp(&db)
        });
        candidates.truncate(k);
        candidates
    }

    pub fn find_nearest_by_type(
        &self,
        location: Point,
        place_type: PlaceType,
        k: usize,
    ) -> Vec<Place> {
        self.find_nearest_neighbors(location, k, |p| p.place_type == place_type)
    }
}
```

## Dry Run

**Query:** `findNearestByType(user = (0.5, 0.3), RESTAURANT, k = 3)` on the 11 sample places

```
radius = 0.1 -> box [0.4..0.6] x [0.2..0.4] -> 0 restaurants (< 3)
radius = 0.2 -> box [0.3..0.7] x [0.1..0.5] -> 0 restaurants (< 3)
radius = 0.4 -> box [0.1..0.9] x [-0.1..0.7]-> 1 restaurant: Pizza Palace (0.32 km)
radius = 0.8 -> box [-0.3..1.3] x [-0.5..1.1]-> 3 restaurants:
                  Pizza Palace (0.32 km), Taco Town (0.82 km), Burger Barn (0.92 km)
Loop stops (3 >= k = 3)

Sort by Euclidean distance and take 3:
  1. Pizza Palace (0.32 km)
  2. Taco Town    (0.82 km)
  3. Burger Barn  (0.92 km)
```

## Complexity

**Time.** Let $n$ denote the number of stored places, $d$ the tree depth ($d = O(\log n)$ for uniformly distributed points), and $m$ the number of places returned by a range query:

- **Insertion (`addPlace`):** $O(d)$ on average ($O(\log n)$ for balanced spatial distributions).
- **Range query (`findInRange`):** $O(d + m)$ when the query box is small relative to the map, and $O(n)$ in the worst case if the query covers the entire map.
- **$k$-Nearest Neighbors (`findNearestNeighbors`):** $O\!\left(\log(R / r_0) \cdot (d + m_f) + m_f \log m_f\right)$, where $r_0$ is the initial radius, $R$ is the final radius, and $m_f$ is the candidate count in the final box.

**Space.** Each leaf stores up to $C$ places and every point belongs to exactly one leaf:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Construct Quad Tree** ([Construct Quad Tree](construct-quad-tree.md)): compresses a uniform binary grid into a QuadTree by collapsing homogeneous quadrants into single leaves.
- **Best-First Priority-Queue $k$-NN:** push `(minDistToBox(query, node.boundary), node)` into a min-heap and expand quadrants in ascending minimum possible distance, guaranteeing exact Euclidean $k$-NN in a single pass without doubling search windows.
- **Geohash / S2 / H3 Cells:** production mapping systems often pair QuadTrees with space-filling curves (Hilbert or Z-order curves) so nearby 2D coordinates map to contiguous 1D keys in a B-tree or LSM-tree.
