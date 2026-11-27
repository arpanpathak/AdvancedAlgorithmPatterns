#include <vector>
#include <algorithm>

class DestroyingAsteroids {
public:
    /**
     * @param mass      starting mass
     * @param asteroids asteroid masses
     * @return          true iff all can be destroyed
     */
    bool asteroidsDestroyed(int mass, std::vector<int>& asteroids) {
        long long current = mass;
        std::sort(asteroids.begin(), asteroids.end());

        for (int a : asteroids) {
            if (a > current) return false;
            current += a;
        }

        return true;
    }
};
