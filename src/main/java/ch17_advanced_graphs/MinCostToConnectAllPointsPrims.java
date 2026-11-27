import java.util.*;

public class MinCostToConnectAllPointsPrims {
    private record Node(int dest, int weight) {}

    /**
     * @param points points[i] = [x, y]
     * @return       minimum cost to connect all points
     */
    public int minCostConnectPoints(int[][] points) {
        Set<Integer> remaining = new HashSet<>();

        for (int i = 0; i < points.length; i++) remaining.add(i);

        PriorityQueue<Node> pq = new PriorityQueue<>(Comparator.comparingInt(Node::weight));
        pq.add(new Node(0, 0));                    // seed: start the tree at point 0
        int total = 0;

        while (!remaining.isEmpty()) {
            Node node = pq.poll();
            if (!remaining.remove(node.dest())) continue;   // stale entry

            total += node.weight();                // cheapest crossing edge: take it

            for (int other : remaining) {
                pq.add(new Node(other, dist(points, node.dest(), other)));  // extend frontier
            }
        }

        return total;
    }

    private int dist(int[][] p, int a, int b) {
        return Math.abs(p[a][0] - p[b][0]) + Math.abs(p[a][1] - p[b][1]);
    }
}
