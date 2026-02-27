import tkinter as tk
from tkinter import messagebox 
from util import get_event
from components.base_frame import AppFrame

class SchemaEditor(AppFrame):
    def __init__(self, app, parent, *args, **kwargs):
        super().__init__(app, parent, *args, **kwargs)
        schema_frame = tk.LabelFrame(self, text="Schema Definition", padx=8, pady=8)
        schema_frame.pack(fill="x", padx=10, pady=10)

        # -------- Input Fields --------
        tk.Label(schema_frame, text="Property:").grid(row=0, column=0, sticky="w", pady=3)
        self.schema_key_entry = tk.Entry(schema_frame, width=30)
        self.schema_key_entry.grid(row=0, column=1, sticky="w", pady=3, padx=(4, 10))

        tk.Label(schema_frame, text="Default Value:").grid(row=1, column=0, sticky="w", pady=3)
        self.schema_default_entry = tk.Entry(schema_frame, width=30)
        self.schema_default_entry.grid(row=1, column=1, sticky="w", pady=3, padx=(4, 10))
        
        # -------- Buttons --------
        button_frame = tk.Frame(schema_frame)
        button_frame.grid(row=0, column=2, rowspan=2, sticky="nw", padx=5)

        tk.Button(button_frame, text="Add Property",
                width=18, command=self.add_property).pack(anchor="w", pady=2)

        tk.Button(button_frame, text="Reset Schema",
                width=18, command=self.reset_schema).pack(anchor="w", pady=2)

        tk.Button(button_frame, text="Delete Selected",
                width=18, command=self.delete_property).pack(anchor="w", pady=2)

        # -------- List Display --------
        list_frame = tk.Frame(schema_frame)
        list_frame.grid(row=2, column=0, columnspan=3, sticky="w", pady=(8,0))

        self.schema_list = tk.Listbox(list_frame, height=6, width=50, selectmode="extended")
        self.schema_list.grid(row=0, column=0, sticky="w")

        scrollbar = tk.Scrollbar(list_frame, orient="vertical",
                                command=self.schema_list.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.schema_list.config(yscrollcommand=scrollbar.set)

    def get_events(self, kwargs):
        super().get_events(kwargs)
        self.on_add_property = get_event("on_add_property", kwargs)
        self.on_del_property = get_event("on_del_property", kwargs)
        self.on_reset_schema = get_event("on_reset_schema", kwargs)
    
    def import_schema(self):
        self.on_reset_schema()
        for prop, value in self.app.model_schema.to_dict().items():
            self.add_to_schema_list(prop, value)        
        self.on_update()
    
    def add_property(self):
        key = self.schema_key_entry.get().strip()
        if key == "":
            messagebox.showwarning("Property Empty", "Define a property first.")
            return
        if self.app.is_property_exist(key):
            messagebox.showwarning("Property Exist", "Property is already added.")
            return
        value = self.schema_default_entry.get().strip()
        self.app.add_property(key, value)
        self.schema_key_entry.delete(0, "end")
        self.schema_default_entry.delete(0, "end")
        self.add_to_schema_list(key, value)
        self.on_add_property(key)
        self.on_update()
        
    def add_to_schema_list(self,key, value):
        self.schema_list.insert("end", f"{key}: {value if value else "None"}")

    def delete_property(self):
        selection = self.schema_list.curselection()
        if not selection:
            return
        idx = selection[0]
        prop = self.app.model_schema.keys()[idx]
        self.app.delete_property(prop)
        self.schema_list.delete(idx)
        self.on_del_property(prop)
        self.on_update()

    def reset_schema(self):
        self.schema_list.delete(0, "end")
        self.app.reset_model()
        self.on_reset_schema()
        self.on_update()
