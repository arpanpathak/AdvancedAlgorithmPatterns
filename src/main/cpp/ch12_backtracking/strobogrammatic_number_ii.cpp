#include <string>
#include <vector>

class StrobogrammaticNumberII {
    std::vector<std::pair<std::string, std::string>> pairs = {
        {"0", "0"}, {"1", "1"}, {"6", "9"}, {"8", "8"}, {"9", "6"}
    };

    std::vector<std::string> generate(int n, int current) {
        if (current == 0) return {""};
        if (current == 1) return {"0", "1", "8"};

        std::vector<std::string> result;

        for (auto& [l, r] : pairs) {
            if (current == n && l == "0") continue;

            for (auto& inner : generate(n, current - 2)) {
                result.push_back(l + inner + r);
            }
        }

        return result;
    }

public:
    /**
     * @param n target length
     * @return  all length-n strobogrammatic numbers
     */
    std::vector<std::string> findStrobogrammatic(int n) {
        return generate(n, n);
    }
};
