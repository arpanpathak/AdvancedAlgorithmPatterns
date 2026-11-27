public class SingleNumberIII {
    /**
     * @param nums every element appears twice except two
     * @return     the two elements that appear once
     */
    public int[] singleNumber(int[] nums) {
        int xor = 0;

        for (int num : nums) xor ^= num;           // a xor b

        int lowbit = xor & -xor;                   // rightmost set bit where a and b differ
        int a = 0, b = 0;

        for (int num : nums) {
            if ((num & lowbit) != 0) a ^= num;     // group with the bit set
            else b ^= num;                         // group without it
        }

        return new int[]{a, b};
    }
}
