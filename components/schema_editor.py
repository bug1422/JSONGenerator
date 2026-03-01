import tkinter as tk
from tkinter import messagebox 
from utils.tool import get_event
from components.base_frame import *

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
        self.default_value = tk.StringVar()
        self.default_value.trace_add("write", self.on_change_default_value)
        self.schema_default_entry = tk.Entry(schema_frame, width=30, textvariable= self.default_value)
        self.schema_default_entry.grid(row=1, column=1, sticky="w", pady=3, padx=(4, 10))
        
        tk.Label(schema_frame, text="Type Hint:").grid(row=2, column=0, sticky="w", pady=3)
        self.schema_type = tk.Entry(schema_frame, width=30)
        self.schema_type.grid(row=2, column=1, sticky="w", pady=3, padx=(4, 10))
        
        # -------- Buttons --------
        button_frame = tk.Frame(schema_frame)
        button_frame.grid(row=0, column=2, rowspan=2, sticky="nw", padx=5)

        tk.Button(button_frame, text="Add Property",
                width=18, command=self.add_property).pack(anchor="w", pady=2)

        tk.Button(button_frame, text="Reset Schema",
                width=18, command=self.reset_schema).pack(anchor="w", pady=2)

        # -------- List Display --------
        list_frame = tk.Frame(schema_frame, background="green")
        list_frame.grid(row=3, column=0, columnspan= 2, sticky="nsew", pady=(8,0))
        
        schema_frame.grid_rowconfigure(3, weight=1)
        schema_frame.grid_columnconfigure(0, weight=1)
        schema_frame.grid_columnconfigure(1, weight=1)

        # Listbox
        self.schema_list = tk.Listbox(list_frame, height=6, selectmode="extended")
        self.schema_list.grid(row=0, column=0, sticky="nsew")

        # Allow Listbox inside list_frame to expand
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        scrollbar = tk.Scrollbar(list_frame, orient="vertical",
                                command=self.schema_list.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.schema_list.config(yscrollcommand=scrollbar.set)
        
        list_button_frame = tk.Frame(schema_frame)
        list_button_frame.grid(row=3, column=2, columnspan= 2)
        tk.Button(list_button_frame, text="Move Up",
                width=18, command=self.move_prop_up).pack(anchor="w", pady=2)

        tk.Button(list_button_frame, text="Move Down",
                width=18, command=self.move_prop_down).pack(anchor="w", pady=2)

        tk.Button(list_button_frame, text="Delete Selected",
                width=18, command=self.delete_properties).pack(anchor="w", pady=2)


    def on_change_default_value(self, *args):
        self.schema_type.delete(0, "end")
        cur_value = self.default_value.get()
        type_hint = self.app.get_type_hint(cur_value)
        self.schema_type.insert(0, type_hint)
        
    def get_events(self, kwargs):
        super().get_events(kwargs)
        self.on_add_property = get_event("on_add_property", kwargs)
        self.on_del_property = get_event("on_del_property", kwargs)
        self.on_move_up_property = get_event("on_move_up_property", kwargs)
        self.on_move_down_property = get_event("on_move_down_property", kwargs)
        self.on_reset_schema = get_event("on_reset_schema", kwargs)
    
    @app_update
    def import_schema(self):
        self.on_reset_schema()
        for prop, value in self.app.model_schema.to_dict().items():
            self.add_to_schema_list(prop, value)        
    
    @app_update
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
        
    @app_update
    def add_to_schema_list(self,key, value):
        self.schema_list.insert("end", f"{key}: {value if value else "None"}")

    @app_update
    def delete_properties(self):
        idxs = self._get_cur_selected_idxs()
        properties = self.app.delete_properties(idxs)
        self.schema_list.selection_clear(0, tk.END)
        self.on_del_property(properties)

    @app_update
    def move_prop_up(self):
        idxs = self._get_cur_selected_idxs()
        self.app.move_prop_up(idxs)
        self.refresh_schema_list()
        self._reselect_schema_list(idxs, -1)
        self.on_move_up_property()

    @app_update
    def move_prop_down(self):
        idxs = self._get_cur_selected_idxs()
        self.app.move_prop_down(idxs)
        self.refresh_schema_list()
        self._reselect_schema_list(idxs, 1)
        self.on_move_down_property()
        
    @app_update
    def refresh_schema_list(self):
        self.schema_list.delete(0, "end")
        for key,value in self.app.model_schema.to_dict().items():
            self.add_to_schema_list(key,value)

    @app_update
    def reset_schema(self):
        self.schema_list.delete(0, "end")
        self.app.reset_model()
        self.on_reset_schema()
        
    def _get_cur_selected_idxs(self):
        selection = self.schema_list.curselection()
        if not selection:
            return
        return selection
    
    def _reselect_schema_list(self, idxs, offset = 0):
        self.schema_list.selection_clear(0, tk.END)
        item_len = self.app.model_schema.count()
        new_idxs = []
        for idx in sorted(idxs):
            new_idx = max(0, min(idx + offset, item_len - 1))

            if new_idx in new_idxs:
                new_idxs.append(idx)
            else:
                new_idxs.append(new_idx)

        for i in new_idxs:
            self.schema_list.selection_set(i)