#include <cstdint>
#include <unordered_map>
#include <vector>

class CountNumberOfBadPairs {
public:
    std::int64_t countBadPairs(const std::vector<int>& nums) {
        std::unordered_map<int, std::int64_t> freq;
        freq.reserve(nums.size());
        std::int64_t goodPairs = 0;

        for (std::size_t i = 0; i < nums.size(); ++i) {
            int key = nums[i] - static_cast<int>(i);
            auto& count = freq[key];
            goodPairs += count;
            count++;
        }

        std::int64_t n = static_cast<std::int64_t>(nums.size());
        std::int64_t totalPairs = n * (n - 1) / 2;
        return totalPairs - goodPairs;
    }
};
