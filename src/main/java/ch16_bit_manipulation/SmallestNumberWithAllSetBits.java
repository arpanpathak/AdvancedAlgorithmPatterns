public class SmallestNumberWithAllSetBits {
    /**
     * @param n positive integer
     * @return  smallest number >= n whose bits are all set
     */
    public int smallestNumber(int n) {
        if (n <= 1) return 1;

        int msb = 0;

        while ((1 << msb) <= n) msb++;        // position above n's top bit

        return (1 << msb) - 1;                // all bits set up to that position
    }
}
