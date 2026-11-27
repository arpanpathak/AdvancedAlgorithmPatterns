public class MyHashMap {
    private final int[] keys;
    private final int[] values;

    public MyHashMap() {
        keys = new int[1_000_001];          // key bounds
        values = new int[1_000_001];
    }

    /**
     * @param key   hash key
     * @param value value to store
     */
    public void put(int key, int value) {
        keys[key] = 1;                      // mark present
        values[key] = value;
    }

    /**
     * @param key hash key
     * @return    stored value or -1
     */
    public int get(int key) {
        return keys[key] == 1 ? values[key] : -1;
    }

    /**
     * @param key hash key to remove
     */
    public void remove(int key) {
        keys[key] = 0;
    }
}
