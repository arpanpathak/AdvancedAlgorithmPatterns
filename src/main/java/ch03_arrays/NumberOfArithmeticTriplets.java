import java.util.HashSet;
import java.util.Set;

public class NumberOfArithmeticTriplets {
    public int arithmeticTriplets(int[] nums, int diff) {
        Set<Integer> seen = new HashSet<>();

        for (int x : nums) {
            seen.add(x);
        }

        int count = 0;

        for (int x : nums) {
            if (seen.contains(x - diff) && seen.contains(x - 2 * diff)) {
                count++;
            }
        }

        return count;
    }
}
