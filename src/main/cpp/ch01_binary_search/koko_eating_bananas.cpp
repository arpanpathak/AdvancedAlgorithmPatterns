#include <vector>
#include <algorithm>

class KokoEatingBanana {
public:
    /**
     * @param piles the number of bananas in each pile
     * @param h     the number of hours the guards are away (h >= piles.size())
     * @return      the minimum integer speed k such that all piles finish within h hours
     */
    int minEatingSpeed(const std::vector<int>& piles, int h) {
        int left = 1;
        int right = *std::max_element(piles.begin(), piles.end());  // always-feasible speed

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (canEatAllBananas(piles, h, mid)) {
                right = mid;
            } else {
                left = mid + 1;
            }
        }

        return left;
    }

private:
    /**
     * @param piles the pile sizes
     * @param h     the hour budget
     * @param k     candidate speed to test
     * @return      true iff sum of ceil(pile / k) over all piles is <= h
     */
    bool canEatAllBananas(const std::vector<int>& piles, int h, int k) {
        long long totalHours = 0;

        for (int pile : piles) {
            totalHours += (pile + k - 1LL) / k;   // integer ceiling division
        }

        return totalHours <= h;
    }
};
