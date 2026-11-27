#include <queue>

class HitCounter {
    std::queue<int> hits;

public:
    /**
     * @param timestamp record a hit at this time
     */
    void hit(int timestamp) { hits.push(timestamp); }

    /**
     * @param timestamp query time
     * @return         hits in the last 300 seconds
     */
    int getHits(int timestamp) {
        while (!hits.empty() && hits.front() <= timestamp - 300) hits.pop();
        return (int)hits.size();
    }
};
