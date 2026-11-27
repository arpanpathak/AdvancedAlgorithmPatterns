import java.util.*;

public class FindScoreOfAnArrayAfterMarkingAllElements {
    /**
     * @param nums input array
     * @return     the final score
     */
    public long findScore(int[] nums) {
        int n = nums.length;
        boolean[] marked = new boolean[n];

        PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) ->
            a[0] != b[0] ? a[0] - b[0] : a[1] - b[1]);          // {value, index}

        for (int i = 0; i < n; i++) heap.offer(new int[]{nums[i], i});

        long score = 0;

        while (!heap.isEmpty()) {
            int[] top = heap.poll();
            int idx = top[1];
            if (marked[idx]) continue;

            score += top[0];
            marked[idx] = true;
            if (idx > 0) marked[idx - 1] = true;
            if (idx < n - 1) marked[idx + 1] = true;
        }

        return score;
    }
}
