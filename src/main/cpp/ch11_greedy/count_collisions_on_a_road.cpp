#include <string>

class CountCollisionsOnARoad {
public:
    /**
     * @param directions car directions (R, L, S)
     * @return           number of colliding cars
     */
    int countCollisions(std::string directions) {
        int n = directions.size();

        int left = 0;

        while (left < n && directions[left] == 'L') left++;

        int right = n - 1;

        while (right >= 0 && directions[right] == 'R') right--;

        if (left > right) return 0;

        int collisions = 0;

        for (int i = left; i <= right; i++) {
            if (directions[i] != 'S') collisions++;
        }

        return collisions;
    }
};
