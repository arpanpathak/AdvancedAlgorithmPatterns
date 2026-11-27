#include <algorithm>

class RectangleArea {
public:
    /**
     * @return total covered area
     */
    int computeArea(int ax1, int ay1, int ax2, int ay2, int bx1, int by1, int bx2, int by2) {
        int a = (ax2 - ax1) * (ay2 - ay1);
        int b = (bx2 - bx1) * (by2 - by1);

        int ox = std::min(ax2, bx2) - std::max(ax1, bx1);
        int oy = std::min(ay2, by2) - std::max(ay1, by1);

        int overlap = (ox > 0 && oy > 0) ? ox * oy : 0;
        return a + b - overlap;
    }
};
