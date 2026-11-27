#include <vector>
#include <algorithm>

class RectangleAreaII {
public:
    /**
     * @param rectangles [x1, y1, x2, y2] list
     * @return          union area mod 1e9+7
     */
    int rectangleArea(std::vector<std::vector<int>>& rectangles) {
        long long MOD = 1e9 + 7;

        std::vector<int> xs;

        for (auto& r : rectangles) { xs.push_back(r[0]); xs.push_back(r[2]); }
        std::sort(xs.begin(), xs.end());

        long long total = 0;

        for (int i = 0; i < (int)xs.size() - 1; i++) {
            if (xs[i] == xs[i + 1]) continue;

            std::vector<std::pair<int, int>> ys;

            for (auto& r : rectangles) {
                if (r[0] <= xs[i] && xs[i + 1] <= r[2]) ys.push_back({r[1], r[3]});
            }
            if (ys.empty()) continue;

            std::sort(ys.begin(), ys.end());
            long long height = 0, bottom = -1, top = -1;

            for (auto& [y1, y2] : ys) {
                if (y1 > top) { height += top - bottom; bottom = y1; top = y2; }
                else top = std::max(top, y2);
            }
            height += top - bottom;

            total = (total + (long long)(xs[i + 1] - xs[i]) * height) % MOD;
        }

        return (int)total;
    }
};
