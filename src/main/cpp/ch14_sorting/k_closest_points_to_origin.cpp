#include <cstdlib>
#include <vector>

class KClosestPointsToOrigin {
    int dist(const std::vector<int>& p) { return p[0] * p[0] + p[1] * p[1]; }   // squared

    int partition(std::vector<std::vector<int>>& pts, int start, int end) {
        int pivotIdx = start + std::rand() % (end - start + 1);   // random pivot
        std::swap(pts[pivotIdx], pts[end]);
        int pivotDist = dist(pts[end]);

        int i = start;

        for (int j = start; j < end; j++) {
            if (dist(pts[j]) <= pivotDist) std::swap(pts[i++], pts[j]);
        }
        std::swap(pts[i], pts[end]);
        return i;
    }

public:
    /**
     * @param points points[i] = [x, y]
     * @param k      how many closest to return
     * @return       the k closest points to the origin (any order)
     */
    std::vector<std::vector<int>> kClosest(std::vector<std::vector<int>>& points, int k) {
        int start = 0, end = points.size() - 1;

        while (start < end) {
            int pivotIndex = partition(points, start, end);
            if (pivotIndex < k - 1) start = pivotIndex + 1;
            else if (pivotIndex > k - 1) end = pivotIndex - 1;
            else break;
        }

        return std::vector<std::vector<int>>(points.begin(), points.begin() + k);
    }
};
