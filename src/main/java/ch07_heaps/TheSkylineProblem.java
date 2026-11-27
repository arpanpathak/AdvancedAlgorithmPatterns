import java.util.*;

public class TheSkylineProblem {
    /**
     * @param buildings [left, right, height]
     * @return         skyline key points [[x, height], ...]
     */
    public List<List<Integer>> getSkyline(int[][] buildings) {
        List<int[]> points = new ArrayList<>();

        for (int[] b : buildings) {
            points.add(new int[]{b[0], -b[2]});             // start = negative
            points.add(new int[]{b[1], b[2]});              // end = positive
        }
        points.sort((a, b) -> a[0] != b[0] ? a[0] - b[0] : a[1] - b[1]);

        // Max-heap of active heights with lazy deletion via counts
        PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Collections.reverseOrder());
        Map<Integer, Integer> counts = new HashMap<>();
        maxHeap.add(0); counts.put(0, 1);

        List<List<Integer>> result = new ArrayList<>();
        int prev = 0;

        for (int[] p : points) {
            int x = p[0], h = p[1];
            if (h < 0) {                                    // start
                maxHeap.add(-h);
                counts.merge(-h, 1, Integer::sum);
            } else {                                        // end: lazy-delete one occurrence
                counts.merge(h, -1, Integer::sum);

                while (!maxHeap.isEmpty() && counts.getOrDefault(maxHeap.peek(), 0) == 0) {
                    maxHeap.poll();
                }
            }

            int current = maxHeap.peek();
            if (current != prev) {
                result.add(List.of(x, current));
                prev = current;
            }
        }

        return result;
    }
}
