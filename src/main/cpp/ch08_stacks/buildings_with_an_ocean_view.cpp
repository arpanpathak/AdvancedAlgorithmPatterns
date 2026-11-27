#include <vector>
#include <algorithm>

class BuildingsWithAnOceanView {
public:
    /**
     * @param heights building heights
     * @return        indices with an ocean view
     */
    std::vector<int> findBuildings(std::vector<int>& heights) {
        std::vector<int> result;
        int max = 0;

        for (int i = heights.size() - 1; i >= 0; i--) {
            if (heights[i] > max) {
                result.push_back(i);
                max = heights[i];
            }
        }

        std::reverse(result.begin(), result.end());
        return result;
    }
};
