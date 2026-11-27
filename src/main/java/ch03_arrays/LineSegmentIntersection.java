public class LineSegmentIntersection {
    public record Point(long x, long y) {}

    public boolean intersects(Point a, Point b, Point c, Point d) {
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

    private int orientation(Point p, Point q, Point r) {
        long cross = (q.x() - p.x()) * (r.y() - q.y())
                   - (q.y() - p.y()) * (r.x() - q.x());
        if (cross > 0) return -1;
        if (cross < 0) return 1;
        return 0;
    }

    private boolean onSegment(Point p, Point start, Point end) {
        return p.x() >= Math.min(start.x(), end.x())
            && p.x() <= Math.max(start.x(), end.x())
            && p.y() >= Math.min(start.y(), end.y())
            && p.y() <= Math.max(start.y(), end.y());
    }
}
