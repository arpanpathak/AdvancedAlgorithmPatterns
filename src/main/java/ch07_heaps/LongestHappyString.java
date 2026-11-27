import java.util.*;

public class LongestHappyString {
    /**
     * @param a count of 'a'
     * @param b count of 'b'
     * @param c count of 'c'
     * @return  the longest happy string
     */
    public String longestDiverseString(int a, int b, int c) {
        PriorityQueue<int[]> pq = new PriorityQueue<>((x, y) -> y[1] - x[1]);   // char, count
        if (a > 0) pq.offer(new int[]{'a', a});
        if (b > 0) pq.offer(new int[]{'b', b});
        if (c > 0) pq.offer(new int[]{'c', c});

        StringBuilder sb = new StringBuilder();
        char last = ' ';
        int run = 0;

        while (!pq.isEmpty()) {
            int[] top = pq.poll();

            if (last == (char) top[0] && run == 2) {
                if (pq.isEmpty()) break;
                int[] alt = pq.poll();                    // second-most frequent
                sb.append((char) alt[0]);
                last = (char) alt[0];
                run = 1;
                if (alt[1] > 1) pq.offer(new int[]{alt[0], alt[1] - 1});
                pq.offer(top);                            // the blocked char returns
            } else {
                sb.append((char) top[0]);
                if (top[1] > 1) pq.offer(new int[]{top[0], top[1] - 1});
                if (last == (char) top[0]) run++;
                else { last = (char) top[0]; run = 1; }
            }
        }

        return sb.toString();
    }
}
