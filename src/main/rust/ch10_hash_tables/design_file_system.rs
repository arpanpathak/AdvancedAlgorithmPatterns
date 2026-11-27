use std::collections::HashMap;

struct FileSystem {
    map: HashMap<String, i32>,
}

impl FileSystem {
    fn new() -> Self {
        Self { map: HashMap::new() }
    }

    /// @param path  absolute path
    /// @param value assigned value
    /// @return      true if created
    fn create_path(&mut self, path: String, value: i32) -> bool {
        if self.map.contains_key(&path) || path == "/" {
            return false;
        }

        let parent = path.rsplit_once('/').map_or("", |(p, _)| p);
        if !parent.is_empty() && !self.map.contains_key(parent) {
            return false;
        }

        self.map.insert(path, value);
        true
    }

    /// @param path absolute path
    /// @return     value or -1
    fn get(&self, path: String) -> i32 {
        self.map.get(&path).map_or(-1, |&v| v)
    }
}
