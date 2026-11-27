#include <vector>

class MyHashMap {
    std::vector<int> keys;
    std::vector<int> values;

public:
    MyHashMap() : keys(1000001, 0), values(1000001, 0) {}

    /**
     * @param key   hash key
     * @param value value to store
     */
    void put(int key, int value) {
        keys[key] = 1;                      // mark present
        values[key] = value;
    }

    /**
     * @param key hash key
     * @return    stored value or -1
     */
    int get(int key) {
        return keys[key] ? values[key] : -1;
    }

    /**
     * @param key hash key to remove
     */
    void remove(int key) {
        keys[key] = 0;
    }
};
