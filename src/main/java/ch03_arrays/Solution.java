import java.util.*;

public class Solution {
    private final int[] original;
    private final Random rand = new Random();

    public Solution(int[] nums) { original = nums.clone(); }

    /**
     * @return the original array
     */
    public int[] reset() { return original.clone(); }

    /**
     * @return a uniformly random permutation
     */
    public int[] shuffle() {
        int[] a = original.clone();

        for (int i = a.length - 1; i > 0; i--) {
            int j = rand.nextInt(i + 1);       // uniform in [0, i]
            int t = a[i]; a[i] = a[j]; a[j] = t;
        }

        return a;
    }
}
