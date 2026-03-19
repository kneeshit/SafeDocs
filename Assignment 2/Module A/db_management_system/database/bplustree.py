"""B+ Tree implementation from scratch for database indexing."""


class BPlusTreeNode:
    """A node in the B+ Tree."""

    def __init__(self, is_leaf=False):
        self.is_leaf = is_leaf
        self.keys = []
        self.children = []  # Child pointers (internal) or values (leaf)
        self.values = []  # Only used by leaf nodes to store associated records
        self.next = None  # Linked list pointer for leaf nodes
        self.parent = None

    def __repr__(self):
        return f"BPlusTreeNode(keys={self.keys}, is_leaf={self.is_leaf})"


class BPlusTree:
    """B+ Tree supporting insertion, deletion, search, range queries, and value storage."""

    def __init__(self, order=4):
        """
        Initialize B+ Tree.

        Args:
            order: Maximum number of children per internal node.
                   Each node can hold at most (order - 1) keys.
        """
        if order < 3:
            raise ValueError("Order must be at least 3.")
        self.order = order
        self.root = BPlusTreeNode(is_leaf=True)
        self._size = 0

    @property
    def max_keys(self):
        return self.order - 1

    @property
    def min_keys_leaf(self):
        return (self.order - 1) // 2

    @property
    def min_keys_internal(self):
        return (self.order) // 2 - 1

    def __len__(self):
        return self._size

    # ------------------------------------------------------------------ #
    #  Search
    # ------------------------------------------------------------------ #
    def _find_leaf(self, key):
        """Find the leaf node where *key* would reside."""
        node = self.root
        while not node.is_leaf:
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1
            node = node.children[i]
        return node

    def search(self, key):
        """
        Exact-match search. Returns the value associated with *key*, or None.
        """
        leaf = self._find_leaf(key)
        for i, k in enumerate(leaf.keys):
            if k == key:
                return leaf.values[i]
        return None

    def contains(self, key):
        """Return True if key exists in the tree."""
        return self.search(key) is not None

    # ------------------------------------------------------------------ #
    #  Range Query
    # ------------------------------------------------------------------ #
    def range_query(self, start_key, end_key):
        """
        Return list of (key, value) pairs where start_key <= key <= end_key.
        Leverages the leaf linked list for efficient sequential access.
        """
        results = []
        leaf = self._find_leaf(start_key)
        while leaf is not None:
            for i, k in enumerate(leaf.keys):
                if k > end_key:
                    return results
                if k >= start_key:
                    results.append((k, leaf.values[i]))
            leaf = leaf.next
        return results

    # ------------------------------------------------------------------ #
    #  Insertion
    # ------------------------------------------------------------------ #
    def insert(self, key, value=None):
        """Insert a key-value pair. If key exists, update the value."""
        leaf = self._find_leaf(key)

        # Check for duplicate key – update in place
        for i, k in enumerate(leaf.keys):
            if k == key:
                leaf.values[i] = value
                return

        # Insert into leaf in sorted order
        idx = 0
        while idx < len(leaf.keys) and leaf.keys[idx] < key:
            idx += 1
        leaf.keys.insert(idx, key)
        leaf.values.insert(idx, value)
        self._size += 1

        # Split if overflow
        if len(leaf.keys) > self.max_keys:
            self._split_leaf(leaf)

    def _split_leaf(self, leaf):
        """Split a leaf node and push the middle key up."""
        new_leaf = BPlusTreeNode(is_leaf=True)
        mid = len(leaf.keys) // 2

        new_leaf.keys = leaf.keys[mid:]
        new_leaf.values = leaf.values[mid:]
        leaf.keys = leaf.keys[:mid]
        leaf.values = leaf.values[:mid]

        # Maintain linked list
        new_leaf.next = leaf.next
        leaf.next = new_leaf

        push_up_key = new_leaf.keys[0]
        self._insert_into_parent(leaf, push_up_key, new_leaf)

    def _split_internal(self, node):
        """Split an internal node."""
        mid = len(node.keys) // 2
        push_up_key = node.keys[mid]

        new_node = BPlusTreeNode(is_leaf=False)
        new_node.keys = node.keys[mid + 1:]
        new_node.children = node.children[mid + 1:]
        for child in new_node.children:
            child.parent = new_node

        node.keys = node.keys[:mid]
        node.children = node.children[:mid + 1]

        self._insert_into_parent(node, push_up_key, new_node)

    def _insert_into_parent(self, left, key, right):
        """Insert *key* into the parent of *left*, with *right* as the new child."""
        if left.parent is None:
            # Create new root
            new_root = BPlusTreeNode(is_leaf=False)
            new_root.keys = [key]
            new_root.children = [left, right]
            left.parent = new_root
            right.parent = new_root
            self.root = new_root
            return

        parent = left.parent
        # Find position to insert key in parent
        idx = 0
        while idx < len(parent.keys) and parent.keys[idx] < key:
            idx += 1
        parent.keys.insert(idx, key)
        parent.children.insert(idx + 1, right)
        right.parent = parent

        if len(parent.keys) > self.max_keys:
            self._split_internal(parent)

    # ------------------------------------------------------------------ #
    #  Deletion
    # ------------------------------------------------------------------ #
    def delete(self, key):
        """Delete a key from the tree. Returns True if deleted, False if not found."""
        leaf = self._find_leaf(key)

        # Find key in leaf
        key_idx = None
        for i, k in enumerate(leaf.keys):
            if k == key:
                key_idx = i
                break
        if key_idx is None:
            return False

        leaf.keys.pop(key_idx)
        leaf.values.pop(key_idx)
        self._size -= 1

        # If root is a leaf, no underflow handling needed
        if leaf is self.root:
            return True

        # Check underflow
        if len(leaf.keys) < self.min_keys_leaf:
            self._handle_leaf_underflow(leaf)
        else:
            # Only update ancestors if the leaf was NOT merged away
            self._update_ancestor_keys(leaf)
        return True

    def _update_ancestor_keys(self, node):
        """After deletion, update parent keys to reflect current first keys."""
        current = node
        while current.parent is not None:
            parent = current.parent
            if current not in parent.children:
                break
            idx = parent.children.index(current)
            if idx > 0 and len(current.keys) > 0:
                new_key = current.keys[0] if current.is_leaf else self._get_leftmost_key(current)
                if new_key is not None:
                    parent.keys[idx - 1] = new_key
            current = parent

    def _get_leftmost_key(self, node):
        """Get the leftmost key in the subtree rooted at node."""
        while not node.is_leaf:
            node = node.children[0]
        return node.keys[0] if node.keys else None

    def _handle_leaf_underflow(self, leaf):
        """Handle underflow in a leaf node by borrowing or merging."""
        parent = leaf.parent
        if parent is None:
            return
        if leaf not in parent.children:
            return
        idx = parent.children.index(leaf)

        # Try borrow from left sibling
        if idx > 0:
            left_sibling = parent.children[idx - 1]
            if len(left_sibling.keys) > self.min_keys_leaf:
                leaf.keys.insert(0, left_sibling.keys.pop())
                leaf.values.insert(0, left_sibling.values.pop())
                parent.keys[idx - 1] = leaf.keys[0]
                self._update_ancestor_keys(leaf)
                return

        # Try borrow from right sibling
        if idx < len(parent.children) - 1:
            right_sibling = parent.children[idx + 1]
            if len(right_sibling.keys) > self.min_keys_leaf:
                leaf.keys.append(right_sibling.keys.pop(0))
                leaf.values.append(right_sibling.values.pop(0))
                parent.keys[idx] = right_sibling.keys[0]
                self._update_ancestor_keys(leaf)
                return

        # Merge with a sibling
        if idx > 0:
            # Merge leaf INTO left sibling
            left_sibling = parent.children[idx - 1]
            left_sibling.keys.extend(leaf.keys)
            left_sibling.values.extend(leaf.values)
            left_sibling.next = leaf.next
            leaf.parent = None
            parent.children.pop(idx)
            parent.keys.pop(idx - 1)
        elif idx < len(parent.children) - 1:
            # Merge right sibling INTO leaf
            right_sibling = parent.children[idx + 1]
            leaf.keys.extend(right_sibling.keys)
            leaf.values.extend(right_sibling.values)
            leaf.next = right_sibling.next
            right_sibling.parent = None
            parent.children.pop(idx + 1)
            parent.keys.pop(idx)
        else:
            # Only child — nothing to merge with
            return

        # Handle parent underflow
        if parent is self.root:
            if len(parent.keys) == 0:
                self.root = parent.children[0]
                self.root.parent = None
        elif len(parent.keys) < self.min_keys_internal:
            self._handle_internal_underflow(parent)

    def _handle_internal_underflow(self, node):
        """Handle underflow in an internal node."""
        parent = node.parent
        if parent is None:
            return
        if node not in parent.children:
            return
        idx = parent.children.index(node)

        # Try borrow from left sibling
        if idx > 0:
            left_sibling = parent.children[idx - 1]
            if len(left_sibling.keys) > self.min_keys_internal:
                node.keys.insert(0, parent.keys[idx - 1])
                parent.keys[idx - 1] = left_sibling.keys.pop()
                borrowed_child = left_sibling.children.pop()
                borrowed_child.parent = node
                node.children.insert(0, borrowed_child)
                return

        # Try borrow from right sibling
        if idx < len(parent.children) - 1:
            right_sibling = parent.children[idx + 1]
            if len(right_sibling.keys) > self.min_keys_internal:
                node.keys.append(parent.keys[idx])
                parent.keys[idx] = right_sibling.keys.pop(0)
                borrowed_child = right_sibling.children.pop(0)
                borrowed_child.parent = node
                node.children.append(borrowed_child)
                return

        # Merge
        if idx > 0:
            left_sibling = parent.children[idx - 1]
            left_sibling.keys.append(parent.keys[idx - 1])
            left_sibling.keys.extend(node.keys)
            left_sibling.children.extend(node.children)
            for child in node.children:
                child.parent = left_sibling
            node.parent = None
            parent.children.pop(idx)
            parent.keys.pop(idx - 1)
        elif idx < len(parent.children) - 1:
            right_sibling = parent.children[idx + 1]
            node.keys.append(parent.keys[idx])
            node.keys.extend(right_sibling.keys)
            node.children.extend(right_sibling.children)
            for child in right_sibling.children:
                child.parent = node
            right_sibling.parent = None
            parent.children.pop(idx + 1)
            parent.keys.pop(idx)
        else:
            return

        if parent is self.root and len(parent.keys) == 0:
            self.root = parent.children[0]
            self.root.parent = None
        elif parent is not self.root and len(parent.keys) < self.min_keys_internal:
            self._handle_internal_underflow(parent)



    # ------------------------------------------------------------------ #
    #  Update
    # ------------------------------------------------------------------ #
    def update(self, key, value):
        """Update value for an existing key. Returns True if updated, False if not found."""
        leaf = self._find_leaf(key)
        for i, k in enumerate(leaf.keys):
            if k == key:
                leaf.values[i] = value
                return True
        return False

    # ------------------------------------------------------------------ #
    #  Aggregation
    # ------------------------------------------------------------------ #
    def get_all(self):
        """Return all (key, value) pairs in sorted order using leaf linked list."""
        results = []
        node = self.root
        while not node.is_leaf:
            node = node.children[0]
        while node is not None:
            for i, k in enumerate(node.keys):
                results.append((k, node.values[i]))
            node = node.next
        return results

    def count(self):
        """Return number of keys in the tree."""
        return self._size

    def min_key(self):
        """Return the minimum key."""
        node = self.root
        while not node.is_leaf:
            node = node.children[0]
        return node.keys[0] if node.keys else None

    def max_key(self):
        """Return the maximum key."""
        node = self.root
        while not node.is_leaf:
            node = node.children[-1]
        return node.keys[-1] if node.keys else None

    def sum_keys(self):
        """Return sum of all keys."""
        return sum(k for k, _ in self.get_all())

    # ------------------------------------------------------------------ #
    #  Visualization (Graphviz)
    # ------------------------------------------------------------------ #
    def visualize(self, filename="bplustree", view_graph=False):
        """
        Generate a Graphviz visualization of the tree.
        Returns the graphviz.Digraph object.
        """
        try:
            from graphviz import Digraph
        except ImportError:
            raise ImportError("graphviz package is required for visualization. pip install graphviz")

        dot = Digraph(comment="B+ Tree", format="png")
        dot.attr(rankdir="TB", bgcolor="white")
        dot.attr("node", shape="plaintext", fontname="Courier", fontsize="10")
        dot.attr("edge", color="#555555")

        if not self.root.keys:
            dot.node("empty", "Empty Tree")
            return dot

        self._add_nodes_to_graph(dot, self.root, "0")
        self._add_leaf_links(dot)

        if filename:
            dot.render(filename, cleanup=True, view=view_graph)
        return dot

    def _html_table(self, cells, bg_color, ports=None):
        """Build an HTML-like label for a Graphviz node."""
        rows = ""
        for i, cell in enumerate(cells):
            port = f' PORT="{ports[i]}"' if ports else ""
            rows += f'<TD{port} BGCOLOR="{bg_color}" BORDER="1">{cell}</TD>'
        return f'<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0"><TR>{rows}</TR></TABLE>>'

    def _add_nodes_to_graph(self, dot, node, node_id):
        """Recursively add nodes to graphviz graph."""
        if node.is_leaf:
            cells = [str(k) for k in node.keys]
            ports = [f"f{i}" for i in range(len(node.keys))]
            label = self._html_table(cells, "#D5F5E3", ports)
            dot.node(node_id, label)
        else:
            cells = []
            ports = []
            for i in range(len(node.keys)):
                cells.append(" ")
                ports.append(f"p{i}")
                cells.append(str(node.keys[i]))
                ports.append(f"f{i}")
            cells.append(" ")
            ports.append(f"p{len(node.keys)}")
            label = self._html_table(cells, "#E8F4FD", ports)
            dot.node(node_id, label)

        if not node.is_leaf:
            for i, child in enumerate(node.children):
                child_id = f"{node_id}_{i}"
                self._add_nodes_to_graph(dot, child, child_id)
                dot.edge(f"{node_id}:p{i}", child_id)

    def _add_leaf_links(self, dot):
        """Add linked list arrows between leaf nodes."""
        leaf_ids = []
        self._collect_leaf_ids(self.root, "0", leaf_ids)

        for i in range(len(leaf_ids) - 1):
            dot.edge(leaf_ids[i], leaf_ids[i + 1],
                     style="dashed", color="#E74C3C", constraint="false")

    def _collect_leaf_ids(self, node, node_id, leaf_ids):
        """Collect graphviz IDs of leaf nodes in order."""
        if node.is_leaf:
            leaf_ids.append(node_id)
        else:
            for i, child in enumerate(node.children):
                self._collect_leaf_ids(child, f"{node_id}_{i}", leaf_ids)

    def __repr__(self):
        return f"BPlusTree(order={self.order}, size={self._size})"