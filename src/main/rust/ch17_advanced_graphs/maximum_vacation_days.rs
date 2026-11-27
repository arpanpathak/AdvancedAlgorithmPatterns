use std::collections::HashMap;

impl Solution {
    /// @param flights adjacency matrix
    /// @param days    days[city][week]
    /// @return        max vacation days
    pub fn max_vacation_days(flights: Vec<Vec<i32>>, days: Vec<Vec<i32>>) -> i32 {
        let (cities, weeks) = (flights.len(), days[0].len());
        let mut memo = HashMap::new();

        fn solve(city: usize, week: usize, flights: &Vec<Vec<i32>>, days: &Vec<Vec<i32>>,
                 memo: &mut HashMap<(usize, usize), i32>) -> i32 {
            if week == days[0].len() { return 0; }
            if let Some(&v) = memo.get(&(city, week)) { return v; }

            let mut best = 0;

            for nxt in 0..flights.len() {
                if city == nxt || flights[city][nxt] == 1 {
                    best = best.max(days[nxt][week] + solve(nxt, week + 1, flights, days, memo));
                }
            }
            memo.insert((city, week), best);
            best
        }

        solve(0, 0, &flights, &days, &mut memo)
    }
}
