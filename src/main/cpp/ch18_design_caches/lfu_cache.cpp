#include <list>
#include <unordered_map>

class LFUCache {
    int cap, minFreq;
    std::unordered_map<int, int> vals;                          // key -> value
    std::unordered_map<int, int> freq;                          // key -> count
    std::unordered_map<int, std::list<int>> buckets;            // count -> keys (LRU order)
    std::unordered_map<int, std::list<int>::iterator> iters;    // key -> its bucket position

    void bump(int key) {
        int f = freq[key]++;
        buckets[f].erase(iters[key]);                           // leave the old bucket
        if (buckets[f].empty() && f == minFreq) minFreq++;      // min bucket emptied
        buckets[f + 1].push_back(key);                          // join the new bucket
        iters[key] = std::prev(buckets[f + 1].end());
    }

public:
    /** @param capacity max entries before eviction */
    LFUCache(int capacity) : cap(capacity), minFreq(0) {}

    /**
     * @param key lookup key
     * @return    value, or -1 if absent (and bumps the key's frequency)
     */
    int get(int key) {
        if (!vals.count(key)) return -1;
        bump(key);
        return vals[key];
    }

    /**
     * @param key   key to store
     * @param value value to store
     */
    void put(int key, int value) {
        if (cap <= 0) return;
        if (vals.count(key)) { vals[key] = value; bump(key); return; }
        if (static_cast<int>(vals.size()) >= cap) {             // evict: LRU of the min bucket
            int evict = buckets[minFreq].front();
            buckets[minFreq].pop_front();
            vals.erase(evict); freq.erase(evict); iters.erase(evict);
        }
        vals[key] = value; freq[key] = 1; minFreq = 1;
        buckets[1].push_back(key);
        iters[key] = std::prev(buckets[1].end());
    }
};
