#include <vector>
#include <algorithm>
#include <set>

class ConvexHull {
    struct Point { int x, y; };

    static long long cross(const Point& a, const Point& b, const Point& c) {
        return (long long)(b.x - a.x) * (c.y - a.y) - (long long)(b.y - a.y) * (c.x - a.x);
    }

    static std::vector<Point> half(std::vector<Point>& points) {
        std::vector<Point> hull;

        for (const auto& p : points) {
            while (hull.size() >= 2 && cross(hull[hull.size() - 2], hull.back(), p) < 0) {
                hull.pop_back();
            }
            hull.push_back(p);
        }

        return hull;
    }

public:
    /**
     * @param trees point coordinates
     * @return      the convex hull (fence posts)
     */
    std::vector<std::vector<int>> outerTrees(std::vector<std::vector<int>>& trees) {
        if (trees.size() <= 3) return trees;

        std::vector<Point> points;

        for (auto& t : trees) points.push_back({t[0], t[1]});
        std::sort(points.begin(), points.end(), [](const Point& a, const Point& b) {
            return a.x != b.x ? a.x < b.x : a.y < b.y;
        });

        auto lower = half(points);
        std::reverse(points.begin(), points.end());
        auto upper = half(points);

        std::set<std::pair<int, int>> seen;

        for (auto& p : lower) seen.insert({p.x, p.y});
        for (auto& p : upper) seen.insert({p.x, p.y});

        std::vector<std::vector<int>> result;

        for (auto& [x, y] : seen) result.push_back({x, y});
        return result;
    }
};
