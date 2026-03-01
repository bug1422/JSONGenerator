import tkinter as tk
from tkinter import filedialog, messagebox
from app import App
from components.base_frame import *

class JsonPreviewer(AppFrame):
    def __init__(self, app, parent, *args, **kwargs):
        super().__init__(app, parent, *args, **kwargs)
        buttons_frame = tk.Frame(self)
        buttons_frame.pack(fill="x", padx=10, pady=5)

        tk.Button(buttons_frame, text="Copy to Clipboard",
                command=self.copy_to_clipboard
        ).pack(side="left", padx=5)

        tk.Button(buttons_frame, text="Save JSON",
                command=self.save_json
        ).pack(side="left", padx=5)

        self.export_type_hint_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            buttons_frame,
            text="Export item list with type hinting",
            variable=self.export_type_hint_var
        ).pack(side="left", padx=5)

        preview_frame = tk.LabelFrame(self, text="Generated JSON")
        preview_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.json_preview = tk.Text(preview_frame, wrap="none",state="disabled")
        self.json_preview.pack(fill="both", expand=True)
        self.preview_string = tk.StringVar()
        self.preview_string.trace_add("write", self.update_preview_display)
    
    def get_events(self, kwargs):
        super().get_events(kwargs)
        
    @app_update
    def copy_to_clipboard(self):
        self.clipboard_clear()
        self.clipboard_append(self.app.generated_json_str)
        
    def save_json(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")]
        )
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(self.app.generated_json_str)
            messagebox.showinfo("Saved", "JSON File Saved Successfully.")
            
    def update_preview_text(self):
        self.preview_string.set(self.app.generated_json_str)
    
    def update_preview_display(self, *args):
        self.json_preview.config(state="normal")
        self.json_preview.delete("1.0", tk.END)
        self.json_preview.insert("1.0", self.preview_string.get())
        self.json_preview.config(state="disabled")