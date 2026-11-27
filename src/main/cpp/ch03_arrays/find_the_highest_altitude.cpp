#include <vector>
#include <algorithm>

class FindTheHighestAltitude {
public:
    /**
     * @param gain altitude changes
     * @return     highest altitude reached
     */
    int largestAltitude(std::vector<int>& gain) {
        int current = 0, highest = 0;

        for (int g : gain) {
            current += g;
            highest = std::max(highest, current);
        }

        return highest;
    }
};
