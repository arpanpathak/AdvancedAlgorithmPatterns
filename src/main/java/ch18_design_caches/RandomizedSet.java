import java.util.*;

public class RandomizedSet {
    private final List<Integer> list = new ArrayList<>();
    private final Map<Integer, Integer> index = new HashMap<>();
    private final Random random = new Random();

    /**
     * @param val candidate
     * @return    true if newly inserted, false if already present
     */
    public boolean insert(int val) {
        if (index.containsKey(val)) return false;            // already present
        index.put(val, list.size());
        list.add(val);
        return true;
    }

    /**
     * @param val candidate
     * @return    true if removed, false if absent
     */
    public boolean remove(int val) {
        Integer pos = index.get(val);
        if (pos == null) return false;                       // absent

        int last = list.get(list.size() - 1);
        list.set(pos, last);                                 // last element fills the hole
        index.put(last, pos);                                // ...and its index follows
        list.remove(list.size() - 1);                        // pop the back
        index.remove(val);
        return true;
    }

    /** @return a uniformly random existing value */
    public int getRandom() {
        return list.get(random.nextInt(list.size()));
    }
}
