#include <vector>
#include <algorithm>

class MaxChunksToMakeSortedII {
public:
    /**
     * @param arr input array
     * @return    max number of sortable chunks
     */
    int maxChunksToSorted(std::vector<int>& arr) {
        int n = arr.size();
        std::vector<int> leftMax(n), rightMin(n);

        leftMax[0] = arr[0];

        for (int i = 1; i < n; i++) leftMax[i] = std::max(leftMax[i - 1], arr[i]);

        rightMin[n - 1] = arr[n - 1];

        for (int i = n - 2; i >= 0; i--) rightMin[i] = std::min(rightMin[i + 1], arr[i]);

        int chunks = 1;

        for (int i = 0; i < n - 1; i++) {
            if (leftMax[i] <= rightMin[i + 1]) chunks++;
        }

        return chunks;
    }
};
