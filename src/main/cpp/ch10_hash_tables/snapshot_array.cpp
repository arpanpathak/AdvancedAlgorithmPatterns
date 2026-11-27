#include <map>
#include <vector>

class SnapshotArray {
    std::vector<std::map<int, int>> history;
    int snapId = 0;

public:
    SnapshotArray(int length) : history(length) {
        for (auto& h : history) h[0] = 0;
    }

    /**
     * @param index index to set
     * @param val   value
     */
    void set(int index, int val) {
        history[index][snapId] = val;
    }

    /**
     * @return the new snapshot id
     */
    int snap() {
        return snapId++;
    }

    /**
     * @param index  index to read
     * @param snapId snapshot id
     * @return       value at that snapshot
     */
    int get(int index, int snapId) {
        auto it = history[index].upper_bound(snapId);
        if (it == history[index].begin()) return 0;
        return std::prev(it)->second;
    }
};
