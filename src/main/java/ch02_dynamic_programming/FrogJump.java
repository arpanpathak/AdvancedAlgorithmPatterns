import java.util.*;

public class FrogJump {
    /**
     * @param stones the positions of the stones, strictly increasing, starting at 0
     * @return       true iff the frog can reach the last stone under the k-1/k/k+1 rule
     */
    public boolean canCross(int[] stones) {
        Map<Integer, Set<Integer>> stoneMap = new HashMap<>();

        for (int s : stones) stoneMap.put(s, new HashSet<>());
        stoneMap.get(0).add(0);                        // "arrival" jump at the start

        for (int stone : stones) {
            for (int k : stoneMap.get(stone)) {
                for (int step = k - 1; step <= k + 1; step++) {
                    if (step > 0 && stoneMap.containsKey(stone + step)) {
                        stoneMap.get(stone + step).add(step);
                    }
                }
            }
        }

        return !stoneMap.get(stones[stones.length - 1]).isEmpty();
    }
}
