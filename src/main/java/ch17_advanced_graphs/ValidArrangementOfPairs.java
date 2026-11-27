import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class ValidArrangementOfPairs {
    public int[][] validArrangement(int[][] pairs) {
        Map<Integer, Deque<Integer>> graph = new HashMap<>();
        Map<Integer, Integer> degree = new HashMap<>();

        for (int[] pair : pairs) {
            int u = pair[0];
            int v = pair[1];
            graph.computeIfAbsent(u, k -> new ArrayDeque<>()).addLast(v);
            degree.put(u, degree.getOrDefault(u, 0) + 1);
            degree.put(v, degree.getOrDefault(v, 0) - 1);
        }

        int start = pairs[0][0];

        for (Map.Entry<Integer, Integer> entry : degree.entrySet()) {
            if (entry.getValue() == 1) {
                start = entry.getKey();
                break;
            }
        }

        Deque<Integer> stack = new ArrayDeque<>();
        stack.push(start);
        List<Integer> itinerary = new ArrayList<>(pairs.length + 1);

        while (!stack.isEmpty()) {
            int current = stack.peek();
            Deque<Integer> neighbors = graph.get(current);
            if (neighbors != null && !neighbors.isEmpty()) {
                stack.push(neighbors.removeFirst());
            } else {
                itinerary.add(stack.pop());
            }
        }

        int[][] result = new int[pairs.length][2];

        for (int i = itinerary.size() - 2, idx = 0; i >= 0; i--, idx++) {
            result[idx][0] = itinerary.get(i + 1);
            result[idx][1] = itinerary.get(i);
        }

        return result;
    }
}
