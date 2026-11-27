public class Pow {
    /**
     * @param x base
     * @param n exponent (may be negative)
     * @return  x raised to n
     */
    public double myPow(double x, int n) {
        long exp = n;                              // Long: Int.MIN_VALUE safe
        if (exp < 0) { x = 1 / x; exp = -exp; }

        double result = 1.0;

        while (exp > 0) {
            if (exp % 2 == 1) result *= x;         // this bit is set
            x *= x;                                // square for the next bit
            exp /= 2;
        }

        return result;
    }
}
