class NumberOfOneBits {
public:
    /**
     * @param n unsigned 32-bit integer
     * @return  the number of set bits in n
     */
    int hammingWeight(uint32_t n) {
        int count = 0;

        while (n) {
            n &= (n - 1);                      // clear the lowest set bit
            count++;
        }

        return count;
    }
};
