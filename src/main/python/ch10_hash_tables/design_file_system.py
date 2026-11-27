class FileSystem:
    def __init__(self):
        self.map = {}

    def create_path(self, path: str, value: int) -> bool:
        if path in self.map or path == "/":
            return False

        parent = path.rsplit("/", 1)[0]
        if parent and parent not in self.map:
            return False

        self.map[path] = value
        return True

    def get(self, path: str) -> int:
        return self.map.get(path, -1)
