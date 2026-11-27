import java.util.*;

public class RussianDollEnvelopes {
    /**
     * @param envelopes [width, height] pairs
     * @return         max number of nestable envelopes
     */
    public int maxEnvelopes(int[][] envelopes) {
        Arrays.sort(envelopes, (a, b) -> a[0] != b[0]
                ? a[0] - b[0]                 // width ascending
                : b[1] - a[1]);               // height descending (prevents equal-width nesting)

        TreeSet<Integer> tails = new TreeSet<>();

        for (int[] e : envelopes) {
            Integer ceil = tails.ceiling(e[1]);      // patience sorting: replace smallest tail >= h
            if (ceil != null) tails.remove(ceil);
            tails.add(e[1]);
        }

        return tails.size();
    }
}
