"""Table implementation using B+ Tree as the underlying index."""

from .bplustree import BPlusTree


class Table:
    """
    A database table that stores records (dictionaries) indexed by a primary key
    using a B+ Tree.
    """

    def __init__(self, name, columns, primary_key, order=4):
        """
        Initialize a Table.

        Args:
            name: Name of the table.
            columns: List of column names.
            primary_key: Name of the primary key column (must be in columns).
            order: Order of the underlying B+ Tree.
        """
        if primary_key not in columns:
            raise ValueError(f"Primary key '{primary_key}' must be in columns {columns}.")
        self.name = name
        self.columns = list(columns)
        self.primary_key = primary_key
        self.index = BPlusTree(order=order)

    def insert(self, record):
        """
        Insert a record (dict) into the table.

        Args:
            record: Dictionary mapping column names to values.

        Raises:
            ValueError: If primary key is missing or record has invalid columns.
        """
        if self.primary_key not in record:
            raise ValueError(f"Record must contain primary key '{self.primary_key}'.")
        key = record[self.primary_key]
        if self.index.contains(key):
            raise ValueError(f"Duplicate primary key: {key}")
        self.index.insert(key, record)

    def select(self, key):
        """Select a record by primary key. Returns dict or None."""
        return self.index.search(key)

    def select_range(self, start_key, end_key):
        """Select records with primary key in [start_key, end_key]."""
        return [v for _, v in self.index.range_query(start_key, end_key)]

    def update(self, key, updates):
        """
        Update a record by primary key.

        Args:
            key: Primary key of the record to update.
            updates: Dict of column-value pairs to update.

        Returns:
            True if updated, False if not found.
        """
        record = self.index.search(key)
        if record is None:
            return False
        if self.primary_key in updates and updates[self.primary_key] != key:
            raise ValueError("Cannot change primary key via update.")
        record.update(updates)
        return True

    def delete(self, key):
        """Delete a record by primary key. Returns True if deleted."""
        return self.index.delete(key)

    def select_all(self):
        """Return all records in primary key order."""
        return [v for _, v in self.index.get_all()]

    def count(self):
        """Return number of records."""
        return len(self.index)

    def __repr__(self):
        return f"Table(name='{self.name}', columns={self.columns}, records={self.count()})"

