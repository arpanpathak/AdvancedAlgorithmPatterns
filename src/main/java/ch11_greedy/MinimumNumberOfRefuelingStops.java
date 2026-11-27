import java.util.*;

public class MinimumNumberOfRefuelingStops {
    /**
     * @param target      destination distance
     * @param startFuel   initial fuel
     * @param stations    stations[i] = [position, fuel]
     * @return            minimum refueling stops, or -1 if unreachable
     */
    public int minRefuelStops(int target, int startFuel, int[][] stations) {
        PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Collections.reverseOrder());

        int fuel = startFuel, stops = 0, i = 0, n = stations.length;

        while (fuel < target) {
            while (i < n && stations[i][0] <= fuel) {   // reachable stations join the heap
                maxHeap.offer(stations[i][1]);
                i++;
            }
            if (maxHeap.isEmpty()) return -1;           // stuck with no saved options

            fuel += maxHeap.poll();                     // retroactively take the best station
            stops++;
        }

        return stops;
    }
}
