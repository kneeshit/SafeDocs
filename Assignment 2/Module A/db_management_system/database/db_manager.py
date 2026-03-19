"""Database Manager for managing multiple tables."""

from .table import Table


class DatabaseManager:
    """
    Manages a collection of Tables, providing a high-level interface to
    create, drop, and access tables.
    """

    def __init__(self, db_name="default"):
        """
        Initialize the Database Manager.

        Args:
            db_name: Name of the database.
        """
        self.db_name = db_name
        self._tables = {}

    def create_table(self, name, columns, primary_key, order=4):
        """
        Create a new table.

        Args:
            name: Table name (must be unique).
            columns: List of column names.
            primary_key: Primary key column.
            order: B+ Tree order.

        Returns:
            The created Table object.
        """
        if name in self._tables:
            raise ValueError(f"Table '{name}' already exists.")
        table = Table(name, columns, primary_key, order=order)
        self._tables[name] = table
        return table

    def drop_table(self, name):
        """Drop (delete) a table."""
        if name not in self._tables:
            raise ValueError(f"Table '{name}' does not exist.")
        del self._tables[name]

    def get_table(self, name):
        """Get a table by name."""
        if name not in self._tables:
            raise ValueError(f"Table '{name}' does not exist.")
        return self._tables[name]

    def list_tables(self):
        """Return list of table names."""
        return list(self._tables.keys())

    def table_exists(self, name):
        """Check if a table exists."""
        return name in self._tables

    def __repr__(self):
        return f"DatabaseManager(db='{self.db_name}', tables={self.list_tables()})"

