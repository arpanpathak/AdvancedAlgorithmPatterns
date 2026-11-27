import java.util.*;

public class ConvexHull {
    static class Point {
        int x, y;
        Point(int x, int y) { this.x = x; this.y = y; }
    }

    private static int cross(Point a, Point b, Point c) {
        return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    }

    private static List<Point> half(List<Point> points) {
        List<Point> hull = new ArrayList<>();

        for (Point p : points) {
            while (hull.size() >= 2 && cross(hull.get(hull.size() - 2), hull.get(hull.size() - 1), p) < 0) {
                hull.remove(hull.size() - 1);
            }
            hull.add(p);
        }

        return hull;
    }

    /**
     * @param trees point coordinates
     * @return      the convex hull (fence posts)
     */
    public int[][] outerTrees(int[][] trees) {
        if (trees.length <= 3) return trees;

        List<Point> points = new ArrayList<>();

        for (int[] t : trees) points.add(new Point(t[0], t[1]));
        points.sort((a, b) -> a.x != b.x ? a.x - b.x : a.y - b.y);

        List<Point> lower = half(points);
        Collections.reverse(points);
        List<Point> upper = half(points);

        Set<Point> seen = new HashSet<>(lower);
        seen.addAll(upper);

        int[][] result = new int[seen.size()][2];
        int i = 0;

        for (Point p : seen) { result[i][0] = p.x; result[i][1] = p.y; i++; }
        return result;
    }
}
