#include <vector>

class RectangleOverlap {
public:
    /**
     * @param rec1 [x1, y1, x2, y2]
     * @param rec2 [x1, y1, x2, y2]
     * @return     true iff positive-area overlap
     */
    bool isRectangleOverlap(std::vector<int>& rec1, std::vector<int>& rec2) {
        return rec1[0] < rec2[2] && rec2[0] < rec1[2] &&
               rec1[1] < rec2[3] && rec2[1] < rec1[3];
    }
};
