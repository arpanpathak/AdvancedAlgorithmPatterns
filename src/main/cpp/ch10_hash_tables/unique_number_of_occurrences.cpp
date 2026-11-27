#include <unordered_map>
#include <unordered_set>
#include <vector>

class UniqueNumberOfOccurrences {
public:
    /**
     * @param arr input array
     * @return    true iff every frequency occurs exactly once
     */
    bool uniqueOccurrences(std::vector<int>& arr) {
        std::unordered_map<int, int> count;

        for (int num : arr) count[num]++;

        std::unordered_set<int> freq;

        for (auto& [_, c] : count) freq.insert(c);
        return freq.size() == count.size();
    }
};
