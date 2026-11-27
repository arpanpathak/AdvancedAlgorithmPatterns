import java.util.TreeSet;

public class LongestIncreasingSubsequenceTreeSet {
    /**
     * @param nums input array
     * @return     length of the longest strictly increasing subsequence
     */
    public int lengthOfLIS(int[] nums) {
        TreeSet<Integer> tree = new TreeSet<>();

        for (int num : nums) {
            Integer ceil = tree.ceiling(num);
            if (ceil != null) tree.remove(ceil);
            tree.add(num);
        }

        return tree.size();
    }
}
