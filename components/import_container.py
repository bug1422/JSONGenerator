import tkinter as tk
from tkinter import filedialog, messagebox
from app import App
from utils.tool import get_event, get_filename
from components.base_frame import *

class ImportExportContainer(AppFrame):
    def __init__(self, app, parent, *args, **kwargs):
        super().__init__(app, parent, *args, **kwargs)
        import_frame = tk.LabelFrame(self, text="Import / Export", padx=8, pady=8)
        import_frame.pack(fill="x", padx=10, pady=5)
        
        self.export_type_hint_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            import_frame,
            text="Export schema with type hinting",
            variable=self.export_type_hint_var
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        tk.Button(import_frame, text="Import Schema",
                width=18,
                command=self.import_schema_popup
        ).grid(row=1, column=0, padx=5, sticky="w")

        tk.Button(import_frame, text="Export Schema",
                width=18,
                command=self.export_schema_popup
        ).grid(row=1, column=1, padx=5, sticky="e")
    
    def get_events(self, kwargs):
        super().get_events(kwargs)
        self.on_import = get_event("on_import", kwargs)
        self.on_export = get_event("on_export", kwargs)
        
    @app_update
    def import_schema_popup(self):
        file_path = filedialog.askopenfilename(
            title="Import Schema",
            filetypes=[("JSON / Text Files", "*.json *.txt")]
        )
        if not file_path:
            return
        self.app.import_schema(file_path)
        self.on_import()
        messagebox.showinfo("Imported", f"Imported to {get_filename(file_path)}")
        
    @app_update
    def export_schema_popup(self):
        file_path = filedialog.asksaveasfilename(
            title="Export Schema",
            defaultextension=".json",
            filetypes=[("JSON File", "*.json")]
        )
        if not file_path:
            return
        self.app.export_schema(file_path, self.export_type_hint_var.get())
        self.on_export()
        messagebox.showinfo("Exported", f"Exported to {get_filename(file_path)}")