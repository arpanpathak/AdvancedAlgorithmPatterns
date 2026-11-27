#include <map>
#include <cmath>

class DetectSquares {
    std::map<std::pair<int, int>, int> counts;

public:
    /**
     * @param point point to add
     */
    void add(std::vector<int>& point) {
        counts[{point[0], point[1]}]++;
    }

    /**
     * @param point query corner
     * @return      number of squares with this corner
     */
    int count(std::vector<int>& point) {
        int x = point[0], y = point[1];
        int total = 0;

        for (auto& [p, c] : counts) {
            auto [px, py] = p;

            if (x != px && y != py && std::abs(x - px) == std::abs(y - py)) {
                total += c * counts[{x, py}] * counts[{px, y}];
            }
        }

        return total;
    }
};
