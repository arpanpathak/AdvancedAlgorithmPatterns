import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class FindingNumberOfVisibleMountains {
    private record Mountain(int start, int end) {}

    public int visibleMountains(int[][] peaks) {
        Map<Mountain, Integer> counts = new HashMap<>();

        for (int[] peak : peaks) {
            Mountain m = new Mountain(peak[0] - peak[1], peak[0] + peak[1]);
            counts.merge(m, 1, Integer::sum);
        }

        List<Mountain> sorted = new ArrayList<>(counts.keySet());
        sorted.sort(Comparator.comparingInt(Mountain::start)
            .thenComparing(Comparator.comparingInt(Mountain::end).reversed()));

        int maxReach = Integer.MIN_VALUE;
        int visibleCount = 0;

        for (Mountain m : sorted) {
            if (m.end() > maxReach) {
                if (counts.get(m) == 1) {
                    visibleCount++;
                }
                maxReach = m.end();
            }
        }

        return visibleCount;
    }
}
