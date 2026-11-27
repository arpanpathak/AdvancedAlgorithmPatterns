#include <algorithm>
#include <random>
#include <unordered_map>
#include <utility>
#include <vector>

class DualPivotQuickSelect {
public:
    std::vector<int> topKFrequent(const std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;

        for (int num : nums) {
            freq[num]++;
        }

        std::vector<int> unique;
        unique.reserve(freq.size());

        for (const auto& [val, _] : freq) {
            unique.push_back(val);
        }

        auto cmp = [&](int a, int b) -> int {
            if (freq[a] > freq[b]) return -1;
            if (freq[a] < freq[b]) return 1;
            return 0;
        };

        std::mt19937 rng(42);
        quickSelectDual(unique, k - 1, cmp, rng);
        unique.resize(static_cast<size_t>(k));
        return unique;
    }

private:
    template <typename Compare>
    void quickSelectDual(std::vector<int>& arr, int targetIndex, Compare cmp, std::mt19937& rng) {
        int left = 0;
        int right = static_cast<int>(arr.size()) - 1;

        while (left < right) {
            auto [p1, p2] = partitionDual(arr, left, right, cmp, rng);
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

    template <typename Compare>
    std::pair<int, int> partitionDual(
        std::vector<int>& arr, int left, int right, Compare cmp, std::mt19937& rng
    ) {
        std::uniform_int_distribution<int> dist(left, right);
        int r1 = dist(rng);
        int r2 = dist(rng);

        while (r1 == r2 && left != right) {
            r2 = dist(rng);
        }

        std::swap(arr[r1], arr[left]);
        if (r2 == left) r2 = r1;
        std::swap(arr[r2], arr[right]);

        if (cmp(arr[left], arr[right]) > 0) {
            std::swap(arr[left], arr[right]);
        }

        int leftPivot = arr[left];
        int rightPivot = arr[right];
        int smallerBoundary = left + 1;
        int largerBoundary = right - 1;
        int current = left + 1;

        while (current <= largerBoundary) {
            if (cmp(arr[current], leftPivot) < 0) {
                std::swap(arr[current++], arr[smallerBoundary++]);
            } else if (cmp(arr[current], rightPivot) > 0) {
                std::swap(arr[current], arr[largerBoundary--]);
            } else {
                current++;
            }
        }

        std::swap(arr[left], arr[smallerBoundary - 1]);
        std::swap(arr[right], arr[largerBoundary + 1]);
        return {smallerBoundary - 1, largerBoundary + 1};
    }
};
