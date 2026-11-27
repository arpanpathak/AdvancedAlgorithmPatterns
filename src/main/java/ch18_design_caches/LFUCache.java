import java.util.*;

public class LFUCache {
    private final Map<Integer, Integer> vals = new HashMap<>();      // key -> value
    private final Map<Integer, Integer> freq = new HashMap<>();      // key -> count
    private final Map<Integer, LinkedHashSet<Integer>> lists = new HashMap<>();  // count -> keys
    private final int capacity;
    private int min = -1;

    /** @param capacity max entries before eviction */
    public LFUCache(int capacity) {
        this.capacity = capacity;
        lists.put(1, new LinkedHashSet<>());
    }

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and bumps the key's frequency)
     */
    public int get(int key) {
        if (!vals.containsKey(key)) return -1;

        int count = freq.get(key);
        freq.put(key, count + 1);
        lists.get(count).remove(key);                    // leave the old bucket
        if (count == min && lists.get(count).isEmpty()) min++;   // min bucket emptied

        lists.computeIfAbsent(count + 1, k -> new LinkedHashSet<>()).add(key);  // new bucket
        return vals.get(key);
    }

    /**
     * @param key   key to store
     * @param value value to store
     */
    public void put(int key, int value) {
        if (capacity <= 0) return;
        if (vals.containsKey(key)) {
            vals.put(key, value);
            get(key);                                    // update + bump frequency
            return;
        }
        if (vals.size() >= capacity) {                   // evict: LRU of the min bucket
            int evict = lists.get(min).iterator().next();
            lists.get(min).remove(evict);
            vals.remove(evict);
            freq.remove(evict);
        }
        vals.put(key, value);
        freq.put(key, 1);
        min = 1;
        lists.get(1).add(key);
    }
}
