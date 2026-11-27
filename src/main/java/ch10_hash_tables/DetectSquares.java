import java.util.*;

public class DetectSquares {
    private final Map<String, Integer> counts = new HashMap<>();

    private String key(int x, int y) { return x + "," + y; }

    /**
     * @param point point to add
     */
    public void add(int[] point) {
        counts.put(key(point[0], point[1]), counts.getOrDefault(key(point[0], point[1]), 0) + 1);
    }

    /**
     * @param point query corner
     * @return      number of squares with this corner
     */
    public int count(int[] point) {
        int x = point[0], y = point[1];
        int total = 0;

        for (Map.Entry<String, Integer> e : counts.entrySet()) {
            String[] parts = e.getKey().split(",");
            int px = Integer.parseInt(parts[0]), py = Integer.parseInt(parts[1]);

            if (x != px && y != py && Math.abs(x - px) == Math.abs(y - py)) {
                total += e.getValue()
                       * counts.getOrDefault(key(x, py), 0)
                       * counts.getOrDefault(key(px, y), 0);
            }
        }

        return total;
    }
}
