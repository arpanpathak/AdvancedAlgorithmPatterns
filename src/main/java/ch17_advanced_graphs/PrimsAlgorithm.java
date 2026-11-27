import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.Set;

public class PrimsAlgorithm {
    public record Edge(int dest, int weight) {}

    private final Map<Integer, List<Edge>> graph = new HashMap<>();

    public void addEdge(int source, int dest, int weight) {
        graph.computeIfAbsent(source, k -> new ArrayList<>()).add(new Edge(dest, weight));
        graph.computeIfAbsent(dest, k -> new ArrayList<>()).add(new Edge(source, weight));
    }

    public int primsAlgorithm(int startVertex) {
        PriorityQueue<Edge> minHeap = new PriorityQueue<>(Comparator.comparingInt(Edge::weight));
        Set<Integer> inMst = new HashSet<>();
        int totalWeight = 0;

        minHeap.offer(new Edge(startVertex, 0));

        while (!minHeap.isEmpty()) {
            Edge current = minHeap.poll();
            if (!inMst.add(current.dest())) {
                continue;
            }

            totalWeight += current.weight();

            for (Edge next : graph.getOrDefault(current.dest(), Collections.emptyList())) {
                if (!inMst.contains(next.dest())) {
                    minHeap.offer(next);
                }
            }
        }

        return inMst.size() == graph.size() ? totalWeight : -1;
    }
}
