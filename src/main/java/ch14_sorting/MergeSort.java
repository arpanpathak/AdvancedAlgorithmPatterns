public class MergeSort {
    /** @param arr array to sort @param n segment size */
    public void mergeSort(int[] arr, int n) {
        if (n < 2) return;                             // base case
        int mid = n / 2;
        int[] L = new int[mid];
        int[] R = new int[n - mid];
        System.arraycopy(arr, 0, L, 0, mid);           // copy left half
        System.arraycopy(arr, mid, R, 0, n - mid);     // copy right half

        mergeSort(L, mid);                             // sort left
        mergeSort(R, n - mid);                         // sort right
        merge(arr, L, mid, R, n - mid);                // merge back
    }

    /** Merge two sorted halves into arr */
    private void merge(int[] arr, int[] L, int left, int[] R, int right) {
        int i = 0, j = 0, k = 0;

        while (i < left && j < right) arr[k++] = (L[i] <= R[j]) ? L[i++] : R[j++];
        while (i < left) arr[k++] = L[i++];
        while (j < right) arr[k++] = R[j++];
    }
}
