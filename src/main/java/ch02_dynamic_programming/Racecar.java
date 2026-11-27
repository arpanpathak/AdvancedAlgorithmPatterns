import java.util.*;

public class Racecar {
    private Map<String, Integer> memo = new HashMap<>();
    private int target;

    private int dfs(int pos, int speed) {
        if (pos == target) return 0;
        if (pos < -10000 || pos > 10000) return Integer.MAX_VALUE;

        String key = pos + " " + speed;
        if (memo.containsKey(key)) return memo.get(key);

        int reverseSpeed = speed > 0 ? -1 : 1;
        int result = 1 + Math.min(dfs(pos + speed, speed * 2), dfs(pos, reverseSpeed));
        memo.put(key, result);
        return result;
    }

    /**
     * @param target target position
     * @return       min instructions (A/R) to reach it
     */
    public int racecar(int target) {
        this.target = target;
        return dfs(0, 1);
    }
}
