import java.util.*;

public class FreqStack {
    private final Map<Integer, Integer> freq = new HashMap<>();
    private final Map<Integer, Deque<Integer>> groups = new HashMap<>();
    private int maxFreq = 0;

    /**
     * @param val value to push
     */
    public void push(int val) {
        int count = freq.getOrDefault(val, 0) + 1;
        freq.put(val, count);
        maxFreq = Math.max(maxFreq, count);

        groups.computeIfAbsent(count, k -> new ArrayDeque<>()).push(val);
    }

    /**
     * @return the most frequent (most recent) element
     */
    public int pop() {
        int value = groups.get(maxFreq).pop();
        freq.put(value, freq.get(value) - 1);

        if (groups.get(maxFreq).isEmpty()) maxFreq--;
        return value;
    }
}
