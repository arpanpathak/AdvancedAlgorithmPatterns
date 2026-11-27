#include <list>
#include <mutex>
#include <unordered_map>
#include <vector>

template <typename K, typename V>
class ShardedLruCache {
    struct Shard {
        std::mutex mtx;
        int cap;
        std::list<std::pair<K, V>> order;                       // recency (head = LRU)
        std::unordered_map<K, typename std::list<std::pair<K, V>>::iterator> map;

        explicit Shard(int c) : cap(c) {}

        void touch(typename std::unordered_map<K, typename std::list<std::pair<K, V>>::iterator>::iterator it) {
            order.splice(order.end(), order, it->second);
        }

        V get(const K& key) {
            std::lock_guard<std::mutex> lock(mtx);
            auto it = map.find(key);
            if (it == map.end()) return V{};
            touch(it);                                          // refresh recency
            return it->second->second;
        }

        void put(const K& key, const V& value) {
            std::lock_guard<std::mutex> lock(mtx);
            auto it = map.find(key);
            if (it != map.end()) { it->second->second = value; touch(it); return; }
            if (static_cast<int>(map.size()) == cap) {          // evict the LRU (head)
                map.erase(order.front().first);
                order.pop_front();
            }
            order.emplace_back(key, value);
            map[key] = std::prev(order.end());
        }
    };

    std::vector<Shard> shards;

    Shard& shardOf(const K& key) {
        size_t h = std::hash<K>{}(key);
        size_t hash = h ^ (h >> 16);                            // spread
        return shards[hash & (shards.size() - 1)];              // power-of-2 mask
    }

public:
    /** @param totalCapacity total entries @param shardCount power of 2 */
    ShardedLruCache(int totalCapacity, int shardCount)
        : shards([&] {
              std::vector<Shard> v;
              int base = totalCapacity / shardCount, rem = totalCapacity % shardCount;

              for (int i = 0; i < shardCount; i++) v.emplace_back(base + (rem-- > 0 ? 1 : 0));
              return v;
          }()) {}

    V get(const K& key) { return shardOf(key).get(key); }
    void put(const K& key, const V& value) { shardOf(key).put(key, value); }
};
