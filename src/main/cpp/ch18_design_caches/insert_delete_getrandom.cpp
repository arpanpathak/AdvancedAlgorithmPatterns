#include <cstdlib>
#include <unordered_map>
#include <vector>

class RandomizedSet {
    std::vector<int> list;
    std::unordered_map<int, int> index;

public:
    /**
     * @param val candidate
     * @return    true if newly inserted, false if already present
     */
    bool insert(int val) {
        if (index.count(val)) return false;                  // already present
        index[val] = list.size();
        list.push_back(val);
        return true;
    }

    /**
     * @param val candidate
     * @return    true if removed, false if absent
     */
    bool remove(int val) {
        if (!index.count(val)) return false;                 // absent

        int pos = index[val];
        int last = list.back();
        list[pos] = last;                                    // last element fills the hole
        index[last] = pos;                                   // ...and its index follows
        list.pop_back();                                     // pop the back
        index.erase(val);
        return true;
    }

    /** @return a uniformly random existing value */
    int getRandom() {
        return list[rand() % list.size()];
    }
};
