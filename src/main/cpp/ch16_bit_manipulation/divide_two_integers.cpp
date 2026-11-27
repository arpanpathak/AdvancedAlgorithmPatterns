#include <cstdlib>
#include <climits>

class DivideTwoIntegers {
public:
    /**
     * @param dividend numerator
     * @param divisor  denominator (nonzero)
     * @return         truncated quotient
     */
    int divide(int dividend, int divisor) {
        if (dividend == INT_MIN && divisor == -1) return INT_MAX;

        int sign = (dividend < 0) ^ (divisor < 0) ? -1 : 1;

        long long dvd = std::llabs((long long)dividend);
        long long dvs = std::llabs((long long)divisor);
        long long quotient = 0;

        while (dvd >= dvs) {
            long long temp = dvs, multiple = 1;

            while ((temp << 1) <= dvd) {
                temp <<= 1;
                multiple <<= 1;
            }
            dvd -= temp;
            quotient += multiple;
        }

        return (int)(sign * quotient);
    }
};
