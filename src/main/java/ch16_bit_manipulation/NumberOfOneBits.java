public class NumberOfOneBits {
    /**
     * @param n unsigned 32-bit integer
     * @return  the number of set bits in n
     */
    public int hammingWeight(int n) {
        int count = 0;

        while (n != 0) {
            n &= (n - 1);                      // clear the lowest set bit
            count++;
        }

        return count;
    }
}
