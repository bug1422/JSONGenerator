class DynamicObject:
    def __init__(self):
        super().__setattr__("_data", {})

    def add_property(self, name, default_value= None):
        """Add a dynamic property."""
        self._data[name] = default_value

    def remove_property(self, name):
        """Remove a dynamic property if it exists."""
        if name in self._data:
            del self._data[name]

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
