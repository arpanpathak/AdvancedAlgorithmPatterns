import java.util.HashMap;
import java.util.Map;

public class CountNumberOfTrapezoidsI {
    private static final long MOD = 1_000_000_007L;

    public int countTrapezoids(int[][] points) {
        Map<Integer, Integer> yCounts = new HashMap<>();

        for (int[] p : points) {
            yCounts.merge(p[1], 1, Integer::sum);
        }

        long result = 0L;
        long prefixSum = 0L;

        for (int count : yCounts.values()) {
            if (count >= 2) {
                long comb = ((long) count * (count - 1) / 2) % MOD;
                result = (result + prefixSum * comb) % MOD;
                prefixSum = (prefixSum + comb) % MOD;
            }
        }

        return (int) result;
    }
}
