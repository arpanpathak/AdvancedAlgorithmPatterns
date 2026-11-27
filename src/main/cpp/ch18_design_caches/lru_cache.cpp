#include <list>
#include <unordered_map>

class LRUCache {
    std::list<std::pair<int, int>> order;                  // recency order (head = LRU)
    std::unordered_map<int, std::list<std::pair<int, int>>::iterator> map;
    int cap;

    void touch(std::unordered_map<int, std::list<std::pair<int, int>>::iterator>::iterator it) {
        order.splice(order.end(), order, it->second);      // move to the tail (most recent)
    }

public:
    /** @param capacity max entries before eviction */
    LRUCache(int capacity) : cap(capacity) {}

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and marks the key recently used)
     */
    int get(int key) {
        auto it = map.find(key);
        if (it == map.end()) return -1;
        touch(it);                                          // refresh recency
        return it->second->second;
    }

    /**
     * @param key   key to store
     * @param value value to store (also marks the key recently used)
     */
    void put(int key, int value) {
        auto it = map.find(key);
        if (it != map.end()) {                              // update: refresh recency
            it->second->second = value;
            touch(it);
            return;
        }
        if (static_cast<int>(map.size()) == cap) {          // evict the LRU (head)
            map.erase(order.front().first);
            order.pop_front();
        }
        order.emplace_back(key, value);
        map[key] = std::prev(order.end());
    }
};
