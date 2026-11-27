import java.util.*;

class MyHashMapGeneral {
    private static final int SIZE = 10007;              // prime: spreads keys evenly
    private List<int[]>[] buckets = new List[SIZE];

    private int hash(int key) { return key % SIZE; }

    /** @param key non-negative key */
    public void put(int key, int value) {
        int h = hash(key);
        if (buckets[h] == null) buckets[h] = new ArrayList<>();
        for (int[] pair : buckets[h]) {
            if (pair[0] == key) { pair[1] = value; return; }   // update existing
        }
        buckets[h].add(new int[]{key, value});                  // append new
    }

    /** @param key non-negative key */
    public int get(int key) {
        int h = hash(key);
        if (buckets[h] == null) return -1;
        for (int[] pair : buckets[h]) {
            if (pair[0] == key) return pair[1];
        }

        return -1;
    }

    /** @param key non-negative key */
    public void remove(int key) {
        int h = hash(key);
        if (buckets[h] == null) return;
        buckets[h].removeIf(pair -> pair[0] == key);
    }
}
