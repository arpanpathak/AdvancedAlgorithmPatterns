class Pow {
public:
    /**
     * @param x base
     * @param n exponent (may be negative)
     * @return  x raised to n
     */
    double myPow(double x, int n) {
        long long exp = n;                         // Long: INT_MIN safe
        if (exp < 0) { x = 1 / x; exp = -exp; }

        double result = 1.0;

        while (exp > 0) {
            if (exp % 2 == 1) result *= x;         // this bit is set
            x *= x;                                // square for the next bit
            exp /= 2;
        }

        return result;
    }
};
