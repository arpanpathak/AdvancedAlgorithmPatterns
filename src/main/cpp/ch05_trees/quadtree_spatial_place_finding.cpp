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
