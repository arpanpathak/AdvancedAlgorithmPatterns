import java.util.*;

public class ClosestSubsequenceSum {
    private List<Integer> generate(int[] nums, int start, int end) {
        List<Integer> sums = new ArrayList<>();
        int count = end - start;

        for (int mask = 0; mask < (1 << count); mask++) {
            int sum = 0;

            for (int i = 0; i < count; i++) {
                if ((mask & (1 << i)) != 0) sum += nums[start + i];
            }
            sums.add(sum);
        }

        return sums;
    }

    /**
     * @param nums input array
     * @param goal target sum
     * @return     min |subsequence sum - goal|
     */
    public int minAbsDifference(int[] nums, int goal) {
        int n = nums.length;
        List<Integer> left = new ArrayList<>(new HashSet<>(generate(nums, 0, n / 2)));
        List<Integer> right = generate(nums, n / 2, n);
        Collections.sort(right);

        int best = Integer.MAX_VALUE;

        for (int l : left) {
            int target = goal - l;
            int idx = Collections.binarySearch(right, target);
            if (idx < 0) idx = -idx - 1;

            for (int c = idx - 1; c <= idx + 1; c++) {
                if (c >= 0 && c < right.size()) {
                    best = Math.min(best, Math.abs(goal - (l + right.get(c))));
                }
            }
        }

        return best;
    }
}
