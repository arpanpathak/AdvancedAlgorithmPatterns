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
