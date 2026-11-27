import java.util.*;

public class BusRoutes {
    /**
     * @param routes bus -> stops
     * @param source start stop
     * @param target target stop
     * @return      fewest buses, or -1
     */
    public int numBusesToDestination(int[][] routes, int source, int target) {
        if (source == target) return 0;

        Map<Integer, List<Integer>> graph = new HashMap<>();   // stop -> buses through it

        for (int bus = 0; bus < routes.length; bus++) {
            for (int stop : routes[bus]) {
                graph.computeIfAbsent(stop, k -> new ArrayList<>()).add(bus);
            }
        }

        Queue<int[]> queue = new LinkedList<>();               // {stop, busCount}
        Set<Integer> visitedBuses = new HashSet<>();
        Set<Integer> visitedStops = new HashSet<>();
        queue.offer(new int[]{source, 0});
        visitedStops.add(source);

        while (!queue.isEmpty()) {
            int[] top = queue.poll();
            int stop = top[0], count = top[1];

            if (stop == target) return count;

            for (int bus : graph.getOrDefault(stop, List.of())) {
                if (visitedBuses.add(bus)) {                   // first ride of this bus
                    for (int s : routes[bus]) {
                        if (visitedStops.add(s)) {
                            queue.offer(new int[]{s, count + 1});
                        }
                    }
                }
            }
        }

        return -1;
    }
}
