import java.util.*;

public class HIndex {
    /**
     * @param citations citations[i] = citation count of paper i
     * @return         the h-index
     */
    public int hIndex(int[] citations) {
        Integer[] sorted = Arrays.stream(citations).boxed()
                .sorted(Collections.reverseOrder()).toArray(Integer[]::new);  // descending

        for (int i = 0; i < sorted.length; i++) {
            if (sorted[i] < i + 1) return i;          // papers 0..i-1 met the bar
        }

        return sorted.length;                         // every paper met the bar
    }
}
