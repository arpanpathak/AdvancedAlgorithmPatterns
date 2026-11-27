import java.util.*;

public class SnapshotArray {
    private int snapId = 0;
    private final TreeMap<Integer, Integer>[] history;

    @SuppressWarnings("unchecked")
    public SnapshotArray(int length) {
        history = new TreeMap[length];

        for (int i = 0; i < length; i++) {
            history[i] = new TreeMap<>();
            history[i].put(0, 0);
        }
    }

    /**
     * @param index index to set
     * @param val   value
     */
    public void set(int index, int val) {
        history[index].put(snapId, val);
    }

    /**
     * @return the new snapshot id
     */
    public int snap() {
        return snapId++;
    }

    /**
     * @param index  index to read
     * @param snapId snapshot id
     * @return       value at that snapshot
     */
    public int get(int index, int snapId) {
        Map.Entry<Integer, Integer> entry = history[index].floorEntry(snapId);
        return entry == null ? 0 : entry.getValue();
    }
}
