#include <vector>
#include <queue>
#include <algorithm>

class FindKClosestElementsHeap {
public:
    /**
     * @param arr the array (sorted or not) to search in
     * @param k   the number of closest elements to return
     * @param x   the target value to be close to
     * @return    the k closest elements, in sorted order
     */
    std::vector<int> findClosestElements(const std::vector<int>& arr, int k, int x) {
        auto worse = [x](int a, int b) {
            int da = std::abs(a - x), db = std::abs(b - x);
            return da == db ? a < b : da < db;   // max-heap: "less" means "worse" on top
        };
        std::priority_queue<int, std::vector<int>, decltype(worse)> pq(worse);

        for (int element : arr) {
            pq.push(element);
            if ((int)pq.size() > k) pq.pop();
        }
        std::vector<int> result;

        while (!pq.empty()) { result.push_back(pq.top()); pq.pop(); }
        std::sort(result.begin(), result.end());
        return result;
    }
};
