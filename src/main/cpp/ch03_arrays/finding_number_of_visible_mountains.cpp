#include <algorithm>
#include <limits>
#include <map>
#include <utility>
#include <vector>

class FindingNumberOfVisibleMountains {
public:
    int visibleMountains(const std::vector<std::vector<int>>& peaks) {
        std::map<std::pair<int, int>, int> counts;

        for (const auto& peak : peaks) {
            counts[{peak[0] - peak[1], peak[0] + peak[1]}]++;
        }

        std::vector<std::pair<int, int>> sorted;
        sorted.reserve(counts.size());

        for (const auto& [interval, _] : counts) {
            sorted.push_back(interval);
        }

        std::sort(sorted.begin(), sorted.end(), [](const auto& a, const auto& b) {
            if (a.first != b.first) {
                return a.first < b.first;
            }

            return a.second > b.second;
        });

        int maxReach = std::numeric_limits<int>::min();
        int visibleCount = 0;

        for (const auto& interval : sorted) {
            if (interval.second > maxReach) {
                if (counts[interval] == 1) {
                    visibleCount++;
                }
                maxReach = interval.second;
            }
        }

        return visibleCount;
    }
};
