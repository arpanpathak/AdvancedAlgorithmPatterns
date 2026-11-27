import java.util.*;

public class HappyNumber {
    private int next(int n) {
        int sum = 0;

        while (n > 0) {
            int d = n % 10;
            n /= 10;
            sum += d * d;
        }

        return sum;
    }

    /**
     * @param n input number
     * @return  true iff happy
     */
    public boolean isHappy(int n) {
        Set<Integer> seen = new HashSet<>();

        while (n != 1 && seen.add(n)) {
            n = next(n);
        }

        return n == 1;
    }
}
