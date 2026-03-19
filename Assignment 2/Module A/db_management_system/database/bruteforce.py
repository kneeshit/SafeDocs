"""Brute-force (linear list) database for performance comparison."""


class BruteForceDB:
    """
    A simple key-value store using a Python list.
    All operations are O(n) — used as a baseline for benchmarking the B+ Tree.
    """

    def __init__(self):
        self.data = []  # list of (key, value) tuples

    def __len__(self):
        return len(self.data)

    def insert(self, key, value=None):
        """Insert or update a key-value pair. O(n)."""
        for i, (k, _) in enumerate(self.data):
            if k == key:
                self.data[i] = (key, value)
                return
        self.data.append((key, value))

    def search(self, key):
        """Exact-match search. Returns value or None. O(n)."""
        for k, v in self.data:
            if k == key:
                return v
        return None

    def contains(self, key):
        """Return True if key exists. O(n)."""
        return any(k == key for k, _ in self.data)

    def delete(self, key):
        """Delete a key. Returns True if deleted. O(n)."""
        for i, (k, _) in enumerate(self.data):
            if k == key:
                self.data.pop(i)
                return True
        return False

    def range_query(self, start_key, end_key):
        """Return all (key, value) pairs with start_key <= key <= end_key. O(n)."""
        return sorted(
            [(k, v) for k, v in self.data if start_key <= k <= end_key],
            key=lambda x: x[0],
        )

    def update(self, key, value):
        """Update value for existing key. Returns True if updated. O(n)."""
        for i, (k, _) in enumerate(self.data):
            if k == key:
                self.data[i] = (key, value)
                return True
        return False

    def get_all(self):
        """Return all (key, value) pairs sorted by key. O(n log n)."""
        return sorted(self.data, key=lambda x: x[0])

    def count(self):
        return len(self.data)

    def __repr__(self):
        return f"BruteForceDB(size={len(self.data)})"

