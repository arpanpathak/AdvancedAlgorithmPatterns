import java.util.*;

public class CheapestFlightsWithKStops {
    // state: (city, accumulated cost, legs taken so far)
    private record State(int node, int cost, int stops) {}

    /**
     * @param n       number of cities (0..n-1)
     * @param flights flights[i] = [from, to, price]
     * @param src     departure city
     * @param dst     arrival city
     * @param k       max intermediate stops allowed
     * @return        cheapest price with at most k stops, or -1
     */
    public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
        Map<Integer, List<int[]>> graph = new HashMap<>();

        for (int[] f : flights) {
            graph.computeIfAbsent(f[0], x -> new ArrayList<>()).add(new int[]{f[1], f[2]});
        }

        int[] minCost = new int[n];
        Arrays.fill(minCost, Integer.MAX_VALUE);
        PriorityQueue<State> pq = new PriorityQueue<>(Comparator.comparingInt(s -> s.cost));
        pq.offer(new State(src, 0, 0));
        minCost[src] = 0;

        while (!pq.isEmpty()) {
            State s = pq.poll();
            if (s.stops() > k + 1 || s.cost() > minCost[s.node()]) continue;
            minCost[s.node()] = s.cost();

            if (s.node() == dst) return s.cost();

            for (int[] edge : graph.getOrDefault(s.node(), List.of())) {
                pq.offer(new State(edge[0], s.cost() + edge[1], s.stops() + 1));
            }
        }

        return -1;
    }
}
