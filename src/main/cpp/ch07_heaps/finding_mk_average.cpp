#include <deque>
#include <map>

class MKAverage {
    int m, k;
    std::deque<int> window;
    std::map<int, int> low, mid, high;
    int lowSize = 0, midSize = 0, highSize = 0;
    long long midSum = 0;

    void add(std::map<int, int>& map, int v) { map[v]++; }

    void remove(std::map<int, int>& map, int v) {
        if (--map[v] == 0) map.erase(v);
    }

    void rebalance() {
        while (lowSize > k) {
            int x = low.rbegin()->first; remove(low, x); lowSize--;
            add(mid, x); midSize++; midSum += x;
        }

        while (highSize > k) {
            int x = high.begin()->first; remove(high, x); highSize--;
            add(mid, x); midSize++; midSum += x;
        }

        while (lowSize < k && !mid.empty()) {
            int x = mid.begin()->first; remove(mid, x); midSize--; midSum -= x;
            add(low, x); lowSize++;
        }

        while (highSize < k && !mid.empty()) {
            int x = mid.rbegin()->first; remove(mid, x); midSize--; midSum -= x;
            add(high, x); highSize++;
        }
    }

public:
    MKAverage(int m, int k) : m(m), k(k) {}

    /**
     * @param num element to add
     */
    void addElement(int num) {
        window.push_back(num);

        if (lowSize < k || num <= low.rbegin()->first) { add(low, num); lowSize++; }
        else if (highSize < k || num >= high.begin()->first) { add(high, num); highSize++; }
        else { add(mid, num); midSize++; midSum += num; }

        if ((int)window.size() > m) {
            int oldest = window.front(); window.pop_front();
            if (low.count(oldest)) { remove(low, oldest); lowSize--; }
            else if (high.count(oldest)) { remove(high, oldest); highSize--; }
            else { remove(mid, oldest); midSize--; midSum -= oldest; }
        }

        rebalance();
    }

    /**
     * @return average of the middle m-2k elements
     */
    int calculateMKAverage() {
        if ((int)window.size() < m) return -1;
        return (int)(midSum / (m - 2 * k));
    }
};
