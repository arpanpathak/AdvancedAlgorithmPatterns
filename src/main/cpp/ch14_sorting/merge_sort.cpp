#include <vector>

class MergeSort {
    void merge(std::vector<int>& arr, std::vector<int>& L,
               std::vector<int>& R) {
        int i = 0, j = 0, k = 0;

        while (i < (int)L.size() && j < (int)R.size()) arr[k++] = (L[i] <= R[j]) ? L[i++] : R[j++];
        while (i < (int)L.size()) arr[k++] = L[i++];
        while (j < (int)R.size()) arr[k++] = R[j++];
    }

public:
    /** @param arr array to sort */
    void mergeSort(std::vector<int>& arr) {
        int n = arr.size();
        if (n < 2) return;                             // base case
        int mid = n / 2;

        std::vector<int> L(arr.begin(), arr.begin() + mid);   // copy left half
        std::vector<int> R(arr.begin() + mid, arr.end());     // copy right half

        mergeSort(L);                                  // sort left
        mergeSort(R);                                  // sort right
        merge(arr, L, R);                              // merge back
    }
};
