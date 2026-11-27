import java.util.*;

public class WeightedReservoirSampling {
    private record Event(String name, int weight, double key) {}

    /**
     * @param stream events as (item, weight)
     * @param k      reservoir size
     * @return       the sampled items
     */
    public List<String> sample(List<Map.Entry<String, Integer>> stream, int k) {
        PriorityQueue<Event> reservoir = new PriorityQueue<>(k, Comparator.comparingDouble(Event::key));
        Random random = new Random();

        for (Map.Entry<String, Integer> e : stream) {
            double key = Math.pow(random.nextDouble(), 1.0 / e.getValue());   // K_i = U^(1/w)

            if (reservoir.size() < k) {
                reservoir.offer(new Event(e.getKey(), e.getValue(), key));    // fill
            } else if (key > reservoir.peek().key()) {                        // beat the threshold
                reservoir.poll();                                             // evict the weakest
                reservoir.offer(new Event(e.getKey(), e.getValue(), key));    // admit
            }
        }

        return reservoir.stream().map(Event::name).toList();
    }
}
