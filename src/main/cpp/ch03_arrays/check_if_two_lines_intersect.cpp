#include <algorithm>
#include <cstdint>

struct Point {
    std::int64_t x;
    std::int64_t y;
};

class LineSegmentIntersection {
public:
    bool intersects(Point a, Point b, Point c, Point d) const {
        int abc = orientation(a, b, c);
        int abd = orientation(a, b, d);
        int cda = orientation(c, d, a);
        int cdb = orientation(c, d, b);

        if (abc != abd && cda != cdb) {
            return true;
        }

        return (abc == 0 && onSegment(c, a, b))
            || (abd == 0 && onSegment(d, a, b))
            || (cda == 0 && onSegment(a, c, d))
            || (cdb == 0 && onSegment(b, c, d));
    }

private:
    int orientation(Point p, Point q, Point r) const {
        __int128 cross = static_cast<__int128>(q.x - p.x) * (r.y - q.y)
                       - static_cast<__int128>(q.y - p.y) * (r.x - q.x);
        if (cross > 0) return -1;
        if (cross < 0) return 1;
        return 0;
    }

    bool onSegment(Point p, Point start, Point end) const {
        return p.x >= std::min(start.x, end.x)
            && p.x <= std::max(start.x, end.x)
            && p.y >= std::min(start.y, end.y)
            && p.y <= std::max(start.y, end.y);
    }
};
