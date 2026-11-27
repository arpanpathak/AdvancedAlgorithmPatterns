import java.util.*;

public class RankTransformOfAnArray {
    /**
     * @param arr input array
     * @return    rank of each element (equal elements share a rank)
     */
    public int[] arrayRankTransform(int[] arr) {
        int[] sorted = arr.clone();
        Arrays.sort(sorted);

        Map<Integer, Integer> rank = new HashMap<>();
        int r = 1;

        for (int num : sorted) {
            if (!rank.containsKey(num)) rank.put(num, r++);   // first occurrence only
        }

        int[] result = new int[arr.length];

        for (int i = 0; i < arr.length; i++) result[i] = rank.get(arr[i]);
        return result;
    }
}
