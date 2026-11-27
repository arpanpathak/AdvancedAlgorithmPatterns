#include <algorithm>
#include <unordered_map>
#include <vector>

class RankTransformOfAnArray {
public:
    /**
     * @param arr input array
     * @return    rank of each element (equal elements share a rank)
     */
    std::vector<int> arrayRankTransform(std::vector<int>& arr) {
        auto sorted = arr;
        std::sort(sorted.begin(), sorted.end());

        std::unordered_map<int, int> rank;
        int r = 1;

        for (int num : sorted) {
            if (!rank.count(num)) rank[num] = r++;   // first occurrence only
        }

        std::vector<int> result(arr.size());

        for (int i = 0; i < (int)arr.size(); i++) result[i] = rank[arr[i]];
        return result;
    }
};
