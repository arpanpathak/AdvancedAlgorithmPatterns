import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import java.util.Set;

public class FindConnectedComponents {
    public <T> List<Set<T>> findConnectedComponents(Map<T, List<T>> adjacencyList) {
        Set<T> visited = new HashSet<>();
        List<Set<T>> components = new ArrayList<>();

        for (T start : adjacencyList.keySet()) {
            if (!visited.add(start)) {
                continue;
            }

            Set<T> component = new HashSet<>();
            Queue<T> queue = new ArrayDeque<>();
            queue.offer(start);

            while (!queue.isEmpty()) {
                T node = queue.poll();
                component.add(node);

                for (T neighbor : adjacencyList.getOrDefault(node, Collections.emptyList())) {
                    if (visited.add(neighbor)) {
                        queue.offer(neighbor);
                    }
                }
            }

            components.add(component);
        }

        return components;
    }
}
