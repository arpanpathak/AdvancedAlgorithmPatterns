import java.util.*;

public class ReorganizeString {
    /**
     * @param s input string
     * @return  rearrangement with no equal adjacent characters, or ""
     */
    public String reorganizeString(String s) {
        int[] count = new int[26];

        for (char c : s.toCharArray()) count[c - 'a']++;

        int maxCount = 0;

        for (int c : count) maxCount = Math.max(maxCount, c);
        if (maxCount > (s.length() + 1) / 2) return "";    // pigeonhole: impossible

        PriorityQueue<Character> heap = new PriorityQueue<>(
            (a, b) -> count[b - 'a'] != count[a - 'a']
                    ? count[b - 'a'] - count[a - 'a'] : a - b);   // max by count
        for (char c = 'a'; c <= 'z'; c++) if (count[c - 'a'] > 0) heap.offer(c);

        StringBuilder result = new StringBuilder();
        ArrayDeque<Character> wait = new ArrayDeque<>();

        while (!heap.isEmpty()) {
            char c = heap.poll();                        // most frequent remaining
            result.append(c);
            count[c - 'a']--;

            wait.offerLast(c);
            if (wait.size() > 1) {                       // cooldown of 1 expired
                char released = wait.pollFirst();
                if (count[released - 'a'] > 0) heap.offer(released);
            }
        }

        return result.length() == s.length() ? result.toString() : "";
    }
}
