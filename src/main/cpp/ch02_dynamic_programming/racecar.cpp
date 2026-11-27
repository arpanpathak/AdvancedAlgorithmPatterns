#include <unordered_map>
#include <string>
#include <algorithm>
#include <climits>

class Racecar {
    std::unordered_map<std::string, int> memo;
    int target;

    int dfs(int pos, int speed) {
        if (pos == target) return 0;
        if (pos < -10000 || pos > 10000) return INT_MAX;

        std::string key = std::to_string(pos) + " " + std::to_string(speed);
        if (memo.count(key)) return memo[key];

        int rs = speed > 0 ? -1 : 1;
        return memo[key] = 1 + std::min(dfs(pos + speed, speed * 2), dfs(pos, rs));
    }

public:
    /**
     * @param target target position
     * @return       min instructions (A/R) to reach it
     */
    int racecar(int target) {
        this->target = target;
        return dfs(0, 1);
    }
};
