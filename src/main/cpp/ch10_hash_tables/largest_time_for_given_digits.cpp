#include <string>
#include <vector>

class LargestTimeForGivenDigits {
    std::vector<int> digits;
    std::vector<bool> used;
    std::string best;

    void backtrack(std::string cur) {
        if (cur.size() == 4) {
            int h = std::stoi(cur.substr(0, 2));
            int m = std::stoi(cur.substr(2, 2));

            if (h <= 23 && m <= 59 && cur > best) best = cur;
            return;
        }

        for (int i = 0; i < 4; i++) {
            if (!used[i]) {
                used[i] = true;
                backtrack(cur + std::to_string(digits[i]));
                used[i] = false;
            }
        }
    }

public:
    /**
     * @param arr four digits
     * @return    largest valid HH:MM or ""
     */
    std::string largestTimeFromDigits(std::vector<int>& arr) {
        digits = arr;
        used.assign(4, false);
        best = "";
        backtrack("");
        return best;
    }
};
