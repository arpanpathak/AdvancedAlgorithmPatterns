#include <vector>
#include <unordered_map>
#include <unordered_set>

class UniqueNumberOfOccurrences {
public:
    /**
     * @param arr input array
     * @return    true iff all frequencies are distinct
     */
    bool uniqueOccurrences(std::vector<int>& arr) {
        std::unordered_map<int, int> count;

        for (int num : arr) count[num]++;

        std::unordered_set<int> freqs;

        for (auto& [_, f] : count) freqs.insert(f);
        return freqs.size() == count.size();
    }
};
