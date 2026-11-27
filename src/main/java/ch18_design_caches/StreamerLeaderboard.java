import java.util.*;

class Leaderboard {
    private final Map<String, Integer> scores = new HashMap<>();
    private final TreeMap<Integer, Set<String>> tree =
            new TreeMap<>(Collections.reverseOrder());   // score -> ids, descending

    /**
     * @param id    streamer id
     * @param score new viewer count
     */
    public void updateScore(String id, int score) {
        Integer old = scores.get(id);
        if (old != null) {
            Set<String> bucket = tree.get(old);
            bucket.remove(id);
            if (bucket.isEmpty()) tree.remove(old);
        }
        scores.put(id, score);
        tree.computeIfAbsent(score, k -> new HashSet<>()).add(id);
    }

    /**
     * @param k 1-based rank
     * @return  streamer at that rank, or null if out of range
     */
    public String getStreamerAtRank(int k) {
        int seen = 0;

        for (Map.Entry<Integer, Set<String>> e : tree.entrySet()) {
            Set<String> bucket = e.getValue();
            if (seen + bucket.size() >= k) {
                for (String s : bucket) {
                    if (seen == k - 1) return s;
                    seen++;
                }
            }
            seen += bucket.size();
        }

        return null;
    }
}
