public class IncreasingTripletSubsequence {
    /**
     * @param nums input array
     * @return     true iff an increasing triplet exists
     */
    public boolean increasingTriplet(int[] nums) {
        int smallest = Integer.MAX_VALUE, second = Integer.MAX_VALUE;

        for (int num : nums) {
            if (num <= smallest) smallest = num;
            else if (num <= second) second = num;
            else return true;
        }

        return false;
    }
}
