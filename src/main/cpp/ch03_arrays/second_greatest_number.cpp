#include <algorithm>
#include <functional>
#include <optional>
#include <vector>

class SecondGreatestNumber {
public:
    std::optional<int> secondGreatestNumber(std::vector<int> digits) {
        std::sort(digits.begin(), digits.end(), std::greater<int>());

        for (std::size_t i = digits.size(); i-- > 1;) {
            if (digits[i] < digits[i - 1]) {
                std::swap(digits[i], digits[i - 1]);

                int value = 0;

                for (int d : digits) {
                    value = value * 10 + d;
                }

                return value;
            }
        }

        return std::nullopt;
    }
};
