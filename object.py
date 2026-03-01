from utils.type_hint import TypeHint

class DynamicObject:
    def __init__(self):
        self._data = {}

    def add_property(self, name, default_value= None):
        """Add a dynamic property."""
        self._data[name] = default_value

    
    def remove_property(self, name):
        """Remove a dynamic property if it exists."""
        if name in self._data:
            del self._data[name]
            
    def remove_prop_from_indexes(self, prop_indexes: list[int]):
        """Remove dynamic properties if it exists."""
        removed = []
        for idx, prop in enumerate(self._data.keys()):
            if prop_indexes == idx:
                del self._data[prop]
                removed.append(prop)
        return removed
            

    def __getattr__(self, name):
        """Called ONLY if attribute not found normally."""
        if name in self._data:
            return self._data[name]
        raise AttributeError(name)

    def __setattr__(self, name, value):
        """Assign dynamic property."""
        if name == "_data":
            super().__setattr__(name, value)
        else:
            self._data[name] = value

    def __delattr__(self, name):
        """Delete property dynamically."""
        if name in self._data:
            del self._data[name]
        else:
            raise AttributeError(f"No such property: {name}")

    def keys(self):
        return list(self._data.keys())
    
    def values(self):
        return list(self._data.values())
    
    def to_dict(self):
        return dict(self._data)

    def is_empty(self):
        return len(self._data) == 0

    def count(self):
        return len(self._data)

    def _move_prop(self, prop_indexes: list[int], offset: int):
        items = list(self._data.items())
        n = len(items)

        # Sort selected indexes
        prop_indexes = sorted(prop_indexes)

        # --- 1. Calculate target positions per item ---
        target_positions = {}
        for idx in prop_indexes:
            new_pos = idx + offset
            if new_pos < 0:
                new_pos = 0
            elif new_pos >= n:
                new_pos = n - 1
            target_positions[idx] = new_pos

        # --- 2. Avoid swapping between selected items ---
        # Prevent crossing
        if offset < 0:
            for i in range(1, len(prop_indexes)):
                prev = prop_indexes[i-1]
                cur  = prop_indexes[i]
                if target_positions[cur] < target_positions[prev] + 1:
                    target_positions[cur] = target_positions[prev] + 1
        else:
            for i in range(len(prop_indexes)-2, -1, -1):
                nxt  = prop_indexes[i+1]
                cur  = prop_indexes[i]
                if target_positions[cur] > target_positions[nxt] - 1:
                    target_positions[cur] = target_positions[nxt] - 1

        # --- 3. Build new order ---
        new_items = [None] * n
        unselected = [i for i in range(n) if i not in prop_indexes]
        unselected_idx = 0
        for new_idx in range(n):
            if new_idx in target_positions.values():
                continue
            new_items[new_idx] = items[unselected[unselected_idx]]
            unselected_idx += 1
        for old_idx in prop_indexes:
            new_idx = target_positions[old_idx]
            new_items[new_idx] = items[old_idx]

        # Save back
        self._data = dict(new_items)

    def move_prop_up(self, prop_indexes: list[int]):
        self._move_prop(prop_indexes, -1)

    def move_prop_down(self, prop_indexes: list[int]):
        self._move_prop(prop_indexes, +1)