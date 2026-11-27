public class SingleNumber {
    /**
     * @param nums every element appears twice except one
     * @return     the element that appears once
     */
    public int singleNumber(int[] nums) {
        int xor = 0;

        for (int num : nums) xor ^= num;          // pairs cancel, singleton survives
        return xor;
    }
}
