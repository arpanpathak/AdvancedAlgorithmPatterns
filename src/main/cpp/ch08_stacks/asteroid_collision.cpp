#include <vector>

class AsteroidCollision {
public:
    /**
     * @param asteroids signed asteroid sizes
     * @return          survivors after all collisions
     */
    std::vector<int> asteroidCollision(std::vector<int>& asteroids) {
        std::vector<int> stack;

        for (int a : asteroids) {
            if (a > 0) { stack.push_back(a); continue; }

            while (!stack.empty() && stack.back() > 0 && stack.back() < -a) {
                stack.pop_back();                       // the + loses
            }

            if (stack.empty() || stack.back() < 0) stack.push_back(a);
            else if (stack.back() == -a) stack.pop_back();   // both die
        }

        return stack;
    }
};
