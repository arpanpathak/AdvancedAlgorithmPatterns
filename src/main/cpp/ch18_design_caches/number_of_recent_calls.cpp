#include <queue>

class NumberOfRecentCalls {
    std::queue<int> q;

public:
    /**
     * @param t ping time (strictly increasing)
     * @return  pings in the last 3000 ms
     */
    int ping(int t) {
        while (!q.empty() && q.front() < t - 3000) q.pop();
        q.push(t);
        return (int)q.size();
    }
};
