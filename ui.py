import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from app import App
from components.schema_editor import SchemaEditor
from components.import_container import ImportExportContainer
from components.item_container import ItemContainer
from components.json_previewer import JsonPreviewer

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
        left_panel,right_panel = self.create_two_panel_layout(self,3,1)
        self.build_item_container(left_panel)
        self.build_json_preview(right_panel)
        
    def build_schema_component(self, parent):
        self.schema_editor = SchemaEditor(self.app, parent,
            on_update = self.update_json_preview,
            on_add_property = self.add_schema_property,
            on_del_property = self.del_schema_property,
            on_move_up_property = self.reorder_property, 
            on_move_down_property = self.reorder_property)
        self.schema_editor.pack(fill="both", expand=True)

    def build_import_component(self,parent):
        self.import_container = ImportExportContainer(
            self.app, parent,
            on_import=self.on_import_schema)
        self.import_container.pack(fill="both", expand=True)
        
    def build_item_container(self, parent):
        self.item_container = ItemContainer(self.app, parent,
            on_update=self.update_json_preview)
        self.item_container.pack(fill="both", expand=True)

    def build_json_preview(self, parent):
        self.json_previewer = JsonPreviewer(self.app, parent)
        self.json_previewer.pack(fill="both", expand=True)

    def create_two_panel_layout(self, parent, 
            left_weight = 1, right_weight = 3):
        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill="both", expand=True)
        
        # Left panel
        left_panel = ttk.Frame(paned, padding=10)
        paned.add(left_panel, weight=left_weight)

        # Right panel
        right_panel = ttk.Frame(paned, padding=10)
        paned.add(right_panel, weight=right_weight)
        return left_panel, right_panel 
    
    def on_import_schema(self):
        self.schema_editor.import_schema()
     
    def add_schema_property(self, prop):
        self.item_container.add_schema_property(prop)
        
    def del_schema_property(self, props):
        self.item_container.del_schema_property(props)
    
    def reorder_property(self):
        self.item_container.reorder_property()
        
    def update_json_preview(self):
        self.json_previewer.update_preview_text()
    