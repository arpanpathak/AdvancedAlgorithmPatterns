import java.util.*;

public class RandomPickIndex {
    private final Map<Integer, List<Integer>> map = new HashMap<>();

    public RandomPickIndex(int[] nums) {
        for (int i = 0; i < nums.length; i++) {
            map.computeIfAbsent(nums[i], k -> new ArrayList<>()).add(i);
        }
    }

    /**
     * @param target search value
     * @return       a uniformly random matching index
     */
    public int pick(int target) {
        List<Integer> indices = map.get(target);
        return indices.get(new Random().nextInt(indices.size()));
    }
}
