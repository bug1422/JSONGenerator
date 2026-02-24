import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from json import dumps

from app import App


class UI(tk.Tk):
    def __init__(self, lang="en"):
        super().__init__()

        self.app = App()
        self.lang = lang

        self.title("JSON Generator")
        self.geometry("900x700")

        self.build_components()

    # ----------------------------------------------------------------------
    # MAIN UI LAYOUT
    # ----------------------------------------------------------------------
    def build_components(self):
        left_panel,right_panel = self.create_two_panel_layout(self)
        self.build_schema_component(left_panel)
        self.build_import_component(right_panel)
        left_panel,right_panel = self.create_two_panel_layout(self)
        self.build_item_input_section(left_panel)
        self.build_json_preview(right_panel)
        
    def build_schema_component(self, parent):
        # ========== SCHEMA SECTION ==========
        schema_frame = tk.LabelFrame(parent, text="Schema Definition", padx=8, pady=8)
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
                width=18, command=self.add_schema_property).pack(anchor="w", pady=2)

        tk.Button(button_frame, text="Reset Schema",
                width=18, command=self.reset_schema).pack(anchor="w", pady=2)

        tk.Button(button_frame, text="Delete Selected",
                width=18, command=self.delete_schema_property).pack(anchor="w", pady=2)

        # -------- List Display --------
        list_frame = tk.Frame(schema_frame)
        list_frame.grid(row=2, column=0, columnspan=3, sticky="w", pady=(8,0))

        self.schema_list = tk.Listbox(list_frame, height=6, width=50, selectmode="extended")
        self.schema_list.grid(row=0, column=0, sticky="w")

        scrollbar = tk.Scrollbar(list_frame, orient="vertical",
                                command=self.schema_list.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.schema_list.config(yscrollcommand=scrollbar.set)

    def build_import_component(self,parent):
        import_frame = tk.LabelFrame(parent, text="Import / Export", padx=8, pady=8)
        import_frame.pack(fill="x", padx=10, pady=5)

        # Import button (accept .json, .txt)
        tk.Button(import_frame, text="Import Schema",
                width=18,
                command=self.import_schema_popup   # create this function later
        ).pack(side="left", padx=5)

        # Export button (save as .json)
        tk.Button(import_frame, text="Export Schema",
                width=18,
                command=self.export_schema_popup   # create this function later
        ).pack(side="left", padx=5)
        
    def build_item_input_section(self, parent):
        tk.Button(parent, text="Add New Item", command=self.add_item_ui).pack(pady=5)

        item_section = tk.LabelFrame(parent, text="Items")
        item_section.pack(fill="both", expand=True, padx=10, pady=10)

        self.item_canvas = tk.Canvas(item_section)
        self.item_canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(item_section, orient="vertical", command=self.item_canvas.yview)
        scrollbar.pack(side="right", fill="y")

        self.item_canvas.configure(yscrollcommand=scrollbar.set)

        self.item_container = tk.Frame(self.item_canvas)
        self.item_canvas.create_window((0, 0), window=self.item_container, anchor="nw")

        # IMPORTANT: update scrollregion when inner frame changes size
        def on_frame_configure(event):
            self.item_canvas.configure(scrollregion=self.item_canvas.bbox("all"))

        self.item_container.bind("<Configure>", on_frame_configure)

        # IMPORTANT: make frame width match canvas width
        def on_canvas_resize(event):
            canvas_width = event.width
            self.item_canvas.itemconfig(self.canvas_window, width=canvas_width)

        self.item_canvas.bind("<Configure>", on_canvas_resize)

        # Optional: enable mouse wheel scrolling
        self.item_canvas.bind_all("<MouseWheel>",
            lambda e: self.item_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
    def build_json_preview(self, parent):
        buttons_frame = tk.Frame(parent)
        buttons_frame.pack(fill="x", padx=10, pady=10)

        tk.Button(buttons_frame, text="Copy to Clipboard",
                command=self.copy_to_clipboard).pack(side="left", padx=5)

        tk.Button(buttons_frame, text="Save JSON",
                command=self.save_json).pack(side="left", padx=5)

        preview_frame = tk.LabelFrame(parent, text="Generated JSON")
        preview_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.json_preview = tk.Text(preview_frame, wrap="none",state="disabled")
        self.json_preview.pack(fill="both", expand=True)
        self.preview_string = tk.StringVar()
        self.preview_string.trace_add("write", self.update_preview_text)

    def create_two_panel_layout(self, parent):
        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill="both", expand=True)
        
        # Left panel
        left_panel = ttk.Frame(paned, padding=10)
        paned.add(left_panel, weight=1)

        # Right panel
        right_panel = ttk.Frame(paned, padding=10)
        paned.add(right_panel, weight=3)
        return left_panel, right_panel 
    
    def reset_schema_list_view(self):
        self.schema_list.delete(0, "end")
        self.reset_item_list_view()

    def reset_item_list_view(self):
        for child in self.item_container.winfo_children():
            child.destroy()
        self.preview_string.set("")
    
    def update_preview_text(self, *args):
        self.json_preview.config(state="normal")
        self.json_preview.delete("1.0", tk.END)
        self.json_preview.insert("1.0", self.preview_string.get())
        self.json_preview.config(state="disabled")
        
    # ----------------------------------------------------------------------
    # SCHEMA MANAGEMENT
    # ----------------------------------------------------------------------
    def add_to_schema_list(self,key, value):
        self.schema_list.insert("end", f"{key}: {value if value else "None"}")

    def add_schema_property(self):
        key = self.schema_key_entry.get().strip()
        if key == "":
            return
        default_value = self.schema_default_entry.get().strip()
        self.app.add_property(key)
        self.add_to_schema_list(key, default_value)
        self.schema_key_entry.delete(0, "end")
        self.reset_item_list_view()        

    def delete_schema_property(self):
        selection = self.schema_list.curselection()
        if not selection:
            return
        idx = selection[0]
        prop = self.app.model_schema.keys()[idx]
        self.app.delete_property(prop)
        self.schema_list.delete(idx)
        self.reset_item_list_view()        
            
    def reset_schema(self):
        self.app.reset_model()
        self.reset_schema_list_view()
        
        # recreate blank container
        self.item_container = tk.Frame(self.item_canvas)
        self.item_canvas.create_window((0, 0), window=self.item_container, anchor="nw")

        self.update_json_preview()

    # ----------------------------------------------------------------------
    # IMPORT MANAGEMENT
    # ----------------------------------------------------------------------
    def import_schema_popup(self):
        file_path = filedialog.askopenfilename(
            title="Import Schema",
            filetypes=[("JSON / Text Files", "*.json *.txt")]
        )
        if not file_path:
            return
        self.app.import_schema(file_path)
        self.reset_schema_list_view()
        for key, value in self.app.model_schema.to_dict().items():
            self.add_to_schema_list(key, value)
        messagebox.showinfo("Imported", "Schema File Imported Successfully.")

    def export_schema_popup(self):
        file_path = filedialog.asksaveasfilename(
            title="Export Schema",
            defaultextension=".json",
            filetypes=[("JSON File", "*.json")]
        )
        if not file_path:
            return
        self.app.export_schema(file_path)
        messagebox.showinfo("Exported", "Schema File Exported Successfully.")

    # ----------------------------------------------------------------------
    # ITEM HANDLING
    # ----------------------------------------------------------------------
    def add_item_ui(self):
        properties = self.app.model_schema.to_dict()
        if not properties:
            messagebox.showwarning("Schema Empty", "Define schema first.")
            return
        self.app.add_item()
        item_idx = len(self.app.item_list) - 1

         # Item panel
        item_frame = tk.LabelFrame(self.item_container, text=f"Item {item_idx}", padx=10, pady=10)
        item_frame.pack(fill="x", pady=5)  # <-- VERTICAL stacking

        entry_vars = {}

        for row, prop in enumerate(properties):
            tk.Label(item_frame, text=prop).grid(row=row, column=0, sticky="w", pady=3)

            var = tk.StringVar()
            var.trace_add("write",
                lambda *args, p=prop, v=var: self.on_item_change(item_idx, p, v.get()))

            entry = tk.Entry(item_frame, width=30, textvariable=var)
            entry.grid(row=row, column=1, sticky="w", padx=5, pady=3)
            entry_vars[prop] = var

        def clear_item():
            for v in entry_vars.values():
                v.set("")
            for p in entry_vars.keys():
                self.on_item_change(item_idx, p, "")
            self.update_json_preview()

        tk.Button(item_frame, text="Clear", command=clear_item)\
            .grid(row=len(properties), column=0, pady=5, sticky="w")

        def delete_item():
            # 1. Remove item from data list
            self.app.delete_item(item_idx)            
            # 2. Remove the frame UI
            item_frame.destroy()

            # 3. Re-label remaining item frames (Item 0, Item 1, ...)
            for new_idx, frame in enumerate(self.item_container.winfo_children()):
                frame.configure(text=f"Item {new_idx}")

            # 4. Update JSON preview
            self.update_json_preview()

        tk.Button(item_frame, text="Delete", fg="red", command=delete_item)\
            .grid(row=len(properties), column=1, pady=5, sticky="e")

        self.item_canvas.update_idletasks()
        self.item_canvas.configure(scrollregion=self.item_canvas.bbox("all"))
        self.update_json_preview()

        
    def on_item_change(self, idx, property, value):
        self.app.update_item_value(idx,property,value)
        self.update_json_preview()

    # ----------------------------------------------------------------------
    # JSON PREVIEW + EXPORT
    # ----------------------------------------------------------------------
    def update_json_preview(self):
        self.preview_string.set(self.app.generated_json_str)

    def copy_to_clipboard(self):
        self.clipboard_clear()
        self.clipboard_append(self.app.generated_json_str)
        self.update()  # ensures clipboard works

    def save_json(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")]
        )
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(self.app.generated_json_str)
            messagebox.showinfo("Saved", "JSON File Saved Successfully.")