#include <cstdint>
#include <unordered_map>
#include <vector>

class CountNumberOfTrapezoidsI {
public:
    int countTrapezoids(const std::vector<std::vector<int>>& points) {
        constexpr std::int64_t MOD = 1'000'000'007LL;
        std::unordered_map<int, int> yCounts;
        yCounts.reserve(points.size());

        for (const auto& p : points) {
            yCounts[p[1]]++;
        }

        std::int64_t result = 0;
        std::int64_t prefixSum = 0;

        for (const auto& [y, count] : yCounts) {
            if (count >= 2) {
                std::int64_t comb = (static_cast<std::int64_t>(count) * (count - 1) / 2) % MOD;
                result = (result + prefixSum * comb) % MOD;
                prefixSum = (prefixSum + comb) % MOD;
            }
        }

        return static_cast<int>(result);
    }
};
