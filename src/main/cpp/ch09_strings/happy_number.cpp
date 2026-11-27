#include <unordered_set>

class HappyNumber {
    int next(int n) {
        int sum = 0;

        while (n > 0) {
            int d = n % 10;
            n /= 10;
            sum += d * d;
        }

        return sum;
    }

public:
    /**
     * @param n input number
     * @return  true iff happy
     */
    bool isHappy(int n) {
        std::unordered_set<int> seen;

        while (n != 1 && !seen.count(n)) {
            seen.insert(n);
            n = next(n);
        }

        return n == 1;
    }
};
