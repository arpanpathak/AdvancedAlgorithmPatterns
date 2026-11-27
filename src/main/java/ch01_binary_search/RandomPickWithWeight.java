import java.util.concurrent.ThreadLocalRandom;

public class RandomPickWithWeight {
    private final int[] prefixSum;
    private final int totalSum;

    /**
     * @param w the positive weights; index i must be picked with probability w[i] / sum(w)
     */
    public RandomPickWithWeight(int[] w) {
        prefixSum = new int[w.length];

        for (int i = 0; i < w.length; i++) {
            prefixSum[i] = (i > 0 ? prefixSum[i - 1] : 0) + w[i];
        }
        totalSum = prefixSum[prefixSum.length - 1];
    }

    /**
     * @return a random index i with probability proportional to w[i]
     */
    public int pickIndex() {
        int r = ThreadLocalRandom.current().nextInt(totalSum);   // [0, totalSum)
        int start = 0, end = prefixSum.length;

        while (start < end) {
            int mid = start + (end - start) / 2;
            if (prefixSum[mid] > r) end = mid;
            else start = mid + 1;
        }

        return start;
    }
}
