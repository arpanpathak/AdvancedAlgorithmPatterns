#include <list>
#include <vector>

class MyHashMap {
    static constexpr int SIZE = 10007;                  // prime: spreads keys evenly
    std::vector<std::list<std::pair<int, int>>> buckets{SIZE};

    int hash(int key) { return key % SIZE; }

public:
    /** @param key non-negative key */
    void put(int key, int value) {
        int h = hash(key);

        for (auto& [k, v] : buckets[h]) {
            if (k == key) { v = value; return; }        // update existing
        }
        buckets[h].push_back({key, value});             // append new
    }

    /** @param key non-negative key */
    int get(int key) {
        int h = hash(key);

        for (auto& [k, v] : buckets[h]) {
            if (k == key) return v;
        }

        return -1;
    }

    /** @param key non-negative key */
    void remove(int key) {
        int h = hash(key);
        buckets[h].remove_if([&](const auto& p) { return p.first == key; });
    }
};
