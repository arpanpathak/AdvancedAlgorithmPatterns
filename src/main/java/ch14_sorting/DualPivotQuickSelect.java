import java.util.*;
import java.util.concurrent.ThreadLocalRandom;

public class DualPivotQuickSelect {
    public int[] topKFrequent(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();

        for (int num : nums) {
            freq.merge(num, 1, Integer::sum);
        }

        int[] unique = new int[freq.size()];
        int idx = 0;

        for (int key : freq.keySet()) {
            unique[idx++] = key;
        }

        Comparator<Integer> descByFreq = (a, b) -> Integer.compare(freq.get(b), freq.get(a));
        quickSelectDual(unique, k - 1, descByFreq);

        return Arrays.copyOfRange(unique, 0, k);
    }

    private void quickSelectDual(int[] arr, int targetIndex, Comparator<Integer> cmp) {
        int left = 0;
        int right = arr.length - 1;

        while (left < right) {
            int[] pivots = partitionDual(arr, left, right, cmp);
            int p1 = pivots[0];
            int p2 = pivots[1];

            if (targetIndex < p1) {
                right = p1 - 1;
            } else if (targetIndex > p2) {
                left = p2 + 1;
            } else if (targetIndex == p1 || targetIndex == p2) {
                return;
            } else {
                left = p1 + 1;
                right = p2 - 1;
            }
        }
    }

    private int[] partitionDual(int[] arr, int left, int right, Comparator<Integer> cmp) {
        ThreadLocalRandom rng = ThreadLocalRandom.current();
        int r1 = rng.nextInt(left, right + 1);
        int r2 = rng.nextInt(left, right + 1);

        while (r1 == r2 && left != right) {
            r2 = rng.nextInt(left, right + 1);
        }

        swap(arr, r1, left);
        if (r2 == left) r2 = r1;
        swap(arr, r2, right);

        if (cmp.compare(arr[left], arr[right]) > 0) {
            swap(arr, left, right);
        }

        int leftPivot = arr[left];
        int rightPivot = arr[right];
        int smallerBoundary = left + 1;
        int largerBoundary = right - 1;
        int current = left + 1;

        while (current <= largerBoundary) {
            if (cmp.compare(arr[current], leftPivot) < 0) {
                swap(arr, current++, smallerBoundary++);
            } else if (cmp.compare(arr[current], rightPivot) > 0) {
                swap(arr, current, largerBoundary--);
            } else {
                current++;
            }
        }

        swap(arr, left, smallerBoundary - 1);
        swap(arr, right, largerBoundary + 1);
        return new int[]{smallerBoundary - 1, largerBoundary + 1};
    }

    private void swap(int[] arr, int i, int j) {
        int tmp = arr[i];
        arr[i] = arr[j];
        arr[j] = tmp;
    }
}
