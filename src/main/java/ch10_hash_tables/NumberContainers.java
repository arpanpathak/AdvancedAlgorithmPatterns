import java.util.*;

public class NumberContainers {
    private final Map<Integer, Integer> indexToNumber = new HashMap<>();
    private final Map<Integer, TreeSet<Integer>> numberToIndices = new HashMap<>();

    /**
     * @param index  position
     * @param number new value
     */
    public void change(int index, int number) {
        if (indexToNumber.containsKey(index)) {
            int old = indexToNumber.get(index);
            numberToIndices.get(old).remove(index);
        }

        indexToNumber.put(index, number);
        numberToIndices.computeIfAbsent(number, k -> new TreeSet<>()).add(index);
    }

    /**
     * @param number search value
     * @return       smallest index holding it or -1
     */
    public int find(int number) {
        TreeSet<Integer> set = numberToIndices.get(number);
        return set == null || set.isEmpty() ? -1 : set.first();
    }
}
