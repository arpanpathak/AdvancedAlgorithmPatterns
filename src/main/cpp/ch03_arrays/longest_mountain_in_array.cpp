#include <vector>
#include <algorithm>

class LongestMountainInArray {
public:
    /**
     * @param arr input array
     * @return    longest mountain length
     */
    int longestMountain(std::vector<int>& arr) {
        int best = 0, i = 1;

        while (i < (int)arr.size() - 1) {
            if (arr[i - 1] < arr[i] && arr[i] > arr[i + 1]) {
                int left = i - 1, right = i + 1;

                while (left > 0 && arr[left - 1] < arr[left]) left--;
                while (right < (int)arr.size() - 1 && arr[right] > arr[right + 1]) right++;

                best = std::max(best, right - left + 1);
                i = right;
            } else {
                i++;
            }
        }

        return best;
    }
};
