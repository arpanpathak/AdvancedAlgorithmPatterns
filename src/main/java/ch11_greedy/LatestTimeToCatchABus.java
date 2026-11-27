import java.util.*;

public class LatestTimeToCatchABus {
    /**
     * @param buses      bus times
     * @param passengers passenger times
     * @param capacity   seats per bus
     * @return           latest catch time
     */
    public int latestTimeCatchTheBus(int[] buses, int[] passengers, int capacity) {
        Arrays.sort(buses);
        Arrays.sort(passengers);

        int idx = 0, count = 0;

        for (int bus : buses) {
            count = 0;

            while (idx < passengers.length && count < capacity && passengers[idx] <= bus) {
                idx++;
                count++;
            }
        }

        int latest = count < capacity ? buses[buses.length - 1] : passengers[idx - 1];

        int i = idx - 1;

        while (i >= 0 && passengers[i] == latest) {
            latest--;
            i--;
        }

        return latest;
    }
}
