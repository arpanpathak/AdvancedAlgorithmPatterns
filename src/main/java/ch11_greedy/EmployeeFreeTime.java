import java.util.*;

public class EmployeeFreeTime {
    /**
     * @param schedule per-employee busy intervals
     * @return         common free intervals
     */
    public List<int[]> employeeFreeTime(List<List<int[]>> schedule) {
        List<int[]> all = new ArrayList<>();

        for (List<int[]> emp : schedule) all.addAll(emp);
        all.sort((a, b) -> a[0] - b[0]);

        List<int[]> free = new ArrayList<>();
        int prevEnd = all.get(0)[1];

        for (int i = 1; i < all.size(); i++) {
            int start = all.get(i)[0], end = all.get(i)[1];

            if (start > prevEnd) free.add(new int[]{prevEnd, start});
            prevEnd = Math.max(prevEnd, end);
        }

        return free;
    }
}
