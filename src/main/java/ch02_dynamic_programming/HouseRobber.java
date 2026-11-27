public class HouseRobber {
    /**
     * @param nums money per house
     * @return     max money without robbing adjacent houses
     */
    public int rob(int[] nums) {
        int include = 0, exclude = 0;

        for (int num : nums) {
            int temp = include;
            include = num + exclude;                 // rob this: skip the previous
            exclude = Math.max(temp, exclude);       // skip this: keep the best so far
        }

        return Math.max(include, exclude);
    }
}
