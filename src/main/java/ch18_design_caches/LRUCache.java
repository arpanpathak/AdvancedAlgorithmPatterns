import java.util.*;

public class LRUCache {
    private final LinkedHashMap<Integer, Integer> cache;

    /** @param capacity max entries before eviction */
    public LRUCache(int capacity) {
        // accessOrder = true: every get moves the entry to the tail (most recent)
        cache = new LinkedHashMap<>(capacity, 0.75f, true) {
            @Override
            protected boolean removeEldestEntry(Map.Entry<Integer, Integer> eldest) {
                return size() > capacity; // auto-evict the LRU entry on overflow
            }
        };
    }

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and marks the key recently used)
     */
    public int get(int key) {
        return cache.getOrDefault(key, -1);   // accessOrder=true refreshes recency automatically
    }

    /**
     * @param key   key to store
     * @param value value to store (also marks the key recently used)
     */
    public void put(int key, int value) {
        cache.put(key, value);                // put on an existing key also refreshes recency
    }
}
