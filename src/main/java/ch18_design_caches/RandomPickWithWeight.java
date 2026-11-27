import java.util.*;

public class RandomPickWithWeight {
    private final int[] prefix;
    private final Random random = new Random();

    public RandomPickWithWeight(int[] w) {
        prefix = new int[w.length];
        prefix[0] = w[0];

        for (int i = 1; i < w.length; i++) prefix[i] = prefix[i - 1] + w[i];
    }

    /**
     * @return an index proportional to its weight
     */
    public int pickIndex() {
        int r = random.nextInt(prefix[prefix.length - 1]) + 1;

        int left = 0, right = prefix.length - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (prefix[mid] < r) left = mid + 1;
            else right = mid;
        }

        return left;
    }
}
