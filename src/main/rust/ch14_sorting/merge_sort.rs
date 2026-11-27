impl Solution {
    /// @param arr array to sort
    /// @return    sorted array
    pub fn merge_sort(arr: Vec<i32>) -> Vec<i32> {
        fn merge(a: &[i32], b: &[i32]) -> Vec<i32> {
            let mut out = Vec::with_capacity(a.len() + b.len());
            let (mut i, mut j) = (0, 0);

            while i < a.len() && j < b.len() {
                if a[i] <= b[j] { out.push(a[i]); i += 1; } else { out.push(b[j]); j += 1; }
            }
            out.extend_from_slice(&a[i..]);
            out.extend_from_slice(&b[j..]);
            out
        }

        if arr.len() < 2 { return arr; }
        let mid = arr.len() / 2;
        merge(&Self::merge_sort(arr[..mid].to_vec()), &Self::merge_sort(arr[mid..].to_vec()))
    }
}
