import tkinter as tk
from tkinter import filedialog
from app import App
from util import get_event
from components.base_frame import AppFrame

class ImportExportContainer(AppFrame):
    def __init__(self, app, parent, *args, **kwargs):
        super().__init__(app, parent, *args, **kwargs)
        import_frame = tk.LabelFrame(self, text="Import / Export", padx=8, pady=8)
        import_frame.pack(fill="x", padx=10, pady=5)

        tk.Button(import_frame, text="Import Schema",
                width=18,
                command=self.import_schema_popup
        ).pack(side="left", padx=5)

        tk.Button(import_frame, text="Export Schema",
                width=18,
                command=self.export_schema_popup
        ).pack(side="left", padx=5)
    
    def get_events(self, kwargs):
        super().get_events(kwargs)
        self.on_import = get_event("on_import", kwargs)
        self.on_export = get_event("on_export", kwargs)
        
    def import_schema_popup(self):
        file_path = filedialog.askopenfilename(
            title="Import Schema",
            filetypes=[("JSON / Text Files", "*.json *.txt")]
        )
        if not file_path:
            return
        self.app.import_schema(file_path)
        self.on_import()
        
    def export_schema_popup(self):
        file_path = filedialog.asksaveasfilename(
            title="Export Schema",
            defaultextension=".json",
            filetypes=[("JSON File", "*.json")]
        )
        if not file_path:
            return
        self.app.export_schema(file_path)
        self.on_export()