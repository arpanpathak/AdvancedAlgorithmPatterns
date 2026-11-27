#include <vector>

class CanPlaceFlowers {
public:
    /**
     * @param flowerbed 0=empty, 1=planted
     * @param n          flowers to plant
     * @return          true iff n flowers can be planted non-adjacently
     */
    bool canPlaceFlowers(std::vector<int>& flowerbed, int n) {
        int planted = 0;

        for (int i = 0; i < (int)flowerbed.size(); i++) {
            bool left = i == 0 || flowerbed[i - 1] == 0;
            bool right = i == (int)flowerbed.size() - 1 || flowerbed[i + 1] == 0;

            if (flowerbed[i] == 0 && left && right) {
                planted++;
                flowerbed[i] = 1;            // plant: block the neighbors
            }
            if (planted >= n) return true;   // early exit
        }

        return false;
    }
};
