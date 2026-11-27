import java.util.*;
import java.util.concurrent.locks.ReentrantLock;

public class ShardedLruCache<K, V> {
    private final LruShard<K, V>[] shards;

    /** @param totalCapacity total entries @param shardCount power of 2 */
    @SuppressWarnings("unchecked")
    public ShardedLruCache(int totalCapacity, int shardCount) {
        if ((shardCount & (shardCount - 1)) != 0) throw new IllegalArgumentException();

        int base = totalCapacity / shardCount, rem = totalCapacity % shardCount;
        shards = new LruShard[shardCount];

        for (int i = 0; i < shardCount; i++) shards[i] = new LruShard<>(base + (rem-- > 0 ? 1 : 0));
    }

    public V get(K key) { return shardOf(key).get(key); }
    public void put(K key, V value) { shardOf(key).put(key, value); }
    public V remove(K key) { return shardOf(key).remove(key); }

    private LruShard<K, V> shardOf(K key) {
        int h = key.hashCode();
        int hash = h ^ (h >>> 16);                        // spread
        return shards[hash & (shards.length - 1)];        // power-of-2 mask
    }

    private static class LruShard<K, V> {
        private final ReentrantLock lock = new ReentrantLock();
        private final LinkedHashMap<K, V> map;

        LruShard(int cap) {
            map = new LinkedHashMap<>(cap, 0.75f, true) { // access-ordered
                @Override protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
                    return size() > cap;                  // auto-evict past capacity
                }
            };
        }

        V get(K key) { lock.lock(); try { return map.get(key); } finally { lock.unlock(); } }
        void put(K key, V value) { lock.lock(); try { map.put(key, value); } finally { lock.unlock(); } }
        V remove(K key) { lock.lock(); try { return map.remove(key); } finally { lock.unlock(); } }
    }
}
