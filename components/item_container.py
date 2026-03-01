import tkinter as tk
from tkinter import messagebox 
from utils.tool import get_event
from components.base_frame import *

class ItemContainer(AppFrame):
    def __init__(self, app, parent, *args, **kwargs):
        super().__init__(app, parent, *args, **kwargs)
        
        self.item_children: list[ItemChild] = []        
        tk.Button(self, text="Add New Item", command=self.add_child).pack(pady=5)

        item_section = tk.LabelFrame(self, text="Items")
        item_section.pack(fill="both", expand=True, padx=10, pady=10)

        self.item_canvas = tk.Canvas(item_section)
        self.item_canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(item_section, orient="vertical", command=self.item_canvas.yview)
        scrollbar.pack(side="right", fill="y")

        self.item_canvas.configure(yscrollcommand=scrollbar.set)

        self.item_container = tk.Frame(self.item_canvas)
        self.item_canvas.create_window((0, 0), window=self.item_container, anchor="nw")

        self.item_container.bind("<Configure>", self._on_frame_configure)

        self.item_canvas.bind_all("<MouseWheel>",
            lambda e: self.item_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
    
    def get_events(self, kwargs):
        super().get_events(kwargs)
        self.on_update_item_value = get_event("on_update_item_value", kwargs)
        self.on_update_item = get_event("on_update_item", kwargs, self.on_update)
        self.on_add_item = get_event("on_add_item", kwargs)
        self.on_clear_item = get_event("on_clear_item", kwargs)
        self.on_del_item = get_event("on_del_item", kwargs)
        self.on_add_prop = get_event("on_add_prop", kwargs)
        self.on_del_prop = get_event("on_del_prop", kwargs)
        self.on_move_property = get_event("on_move_property", kwargs)
    
    def _on_frame_configure(self, event):
        """Update scrollregion to match inner frame."""
        self.item_canvas.configure(scrollregion=self.item_canvas.bbox("all"))

    @app_update
    def add_child(self):
        properties = self.app.model_schema.to_dict()
        if not properties:
            messagebox.showwarning("Schema Empty", "Define schema first.")
            return
        self.app.add_item()
        item_idx = len(self.app.item_list) - 1
        new_item = ItemChild(self.app, item_idx, self.item_container,
            on_update=self.on_update_item,
            on_clear=self.on_clear_item,
            on_del=lambda: (self.item_children.pop(item_idx),
                self.on_del_item()))
        new_item.pack(fill="both",expand=True)
        self.item_canvas.configure(scrollregion=self.item_canvas.bbox("all"))
        self.item_children.append(new_item)
        self.on_add_item()
            
    @app_update
    def reset_item_children(self):
        for child in self.item_children:
            child.del_item()
        
    @app_update
    def add_schema_property(self, prop):
        if len(self.item_children) == 0:
            return
        for child in self.item_children:
            child.add_schema_property(prop)
        self.on_add_prop()
    
    @app_update
    def del_schema_property(self, props):
        if len(self.item_children) == 0:
            return
        for child in self.item_children:
            child.del_schema_property(props)
        self.on_del_prop()
        
    @app_update
    def reorder_property(self):
        for child in self.item_children:
            child.reorder_property()
        self.on_move_property()
            
class ItemChild(AppLabelFrame):
    def __init__(self, app, idx, parent, *args, **kwargs):
        super().__init__(app, parent, *args, **kwargs)
        self.item_idx = idx
        self.text=f"Item {self.item_idx}"
        self.padx=10
        self.pady=10
        
        # Frame for dynamic properties
        self.props_frame = tk.Frame(self)
        self.props_frame.pack(fill="x", pady=5)

        # Frame for buttons
        self.button_frame = tk.Frame(self)
        self.button_frame.pack(fill="x", pady=5)
        
        self.is_clearing_item = False
        properties = self.app.model_schema.to_dict()
        self.prop_widgets = {}
        self.entry_vars = {}
        for idx, (prop, value) in enumerate(properties.items()):
            self._build_prop_input(idx, prop, value)
        prop_len = len(properties)
        tk.Button(self.button_frame, text="Clear", command=self.clear_item)\
            .grid(row=prop_len, column=0, pady=5, sticky="w")
        tk.Button(self.button_frame, text="Delete", fg="red", command=self.del_item)\
            .grid(row=prop_len, column=1, pady=5, sticky="e")
        
        self.update_idletasks()
        
    def get_events(self, kwargs):
        super().get_events(kwargs)
        self.on_clear = get_event("on_clear", kwargs)
        self.on_del = get_event("on_del", kwargs)
        
    def _build_prop_input(self, idx, prop, value = None):
        label = tk.Label(self.props_frame, text=prop)
        label.grid(row=idx, column=0, sticky="w", pady=3)
        
        var = tk.StringVar()
        var.trace_add("write",
            lambda *args, p=prop, v=var: self.on_input_update_property_value(p, v.get()))

        entry = tk.Entry(self.props_frame, width=30, textvariable=var)
        
        if value is not None:
            var.set(value)
        entry.grid(row=idx, column=1, sticky="w", padx=5, pady=3)
        self.entry_vars[prop] = var
        self.prop_widgets[prop] = (label, entry)
        
    def add_schema_property(self, prop):
        prop_len = len(self.app.model_schema.keys())
        default_value = getattr(self.app.model_schema, prop)
        self._build_prop_input(prop_len, prop, default_value)
    
    def del_schema_property(self, props):
        for prop in props:
            label, entry = self.prop_widgets[prop]
            label.destroy()
            entry.destroy()
            del self.entry_vars[prop]
            del self.prop_widgets[prop]
        self.refresh_grid_rows()
    
    def reorder_property(self):
        new_order = list(self.app.get_prop_order())
        self.entry_vars = {
            prop: self.entry_vars[prop]
            for prop in new_order
            if prop in self.entry_vars
        }
        self.prop_widgets = {
            prop: self.prop_widgets[prop]
            for prop in new_order
            if prop in self.prop_widgets
        }
        for idx, prop in enumerate(new_order):
            label, entry = self.prop_widgets[prop]
            label.grid(row=idx, column=0, sticky="w", pady=3)
            entry.grid(row=idx, column=1, sticky="w", padx=5, pady=3)
        
    @app_update
    def clear_item(self):
        self.is_clearing_item = True
        for idx, v in enumerate(self.entry_vars.values()):
            key = self.app.model_schema.keys()[idx]
            v.set(getattr(self.app.model_schema, key))
        self.is_clearing_item = False
        self.app.clear_item_value(self.item_idx)
        self.on_clear()
    
    @app_update
    def del_item(self):
        self.app.delete_item(self.item_idx)
        self.on_del()
        self.destroy()

    @app_update
    def on_input_update_property_value(self, prop, value):
        if self.is_clearing_item is not None and self.is_clearing_item:
            return
        self.app.update_item_value(self.item_idx, prop, value)

    @app_update
    def refresh_grid_rows(self):
        for new_idx, prop in enumerate(self.prop_widgets.keys()):
            label, entry = self.prop_widgets[prop]
            label.grid(row=new_idx, column=0, sticky="w", pady=3)
            entry.grid(row=new_idx, column=1, sticky="w", padx=5, pady=3)