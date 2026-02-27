from object import DynamicObject
from json import dump, dumps, load, JSONDecodeError
import subprocess, platform

def copy2clip(text: str):        
    system = platform.system()

    if system == "Windows":
        # Windows clip.exe
        p = subprocess.Popen(
            ["clip"],
            stdin=subprocess.PIPE,
            close_fds=True
        )
        p.communicate(input=text.encode('utf-16le'))

    elif system == "Darwin":
        # macOS pbcopy
        p = subprocess.Popen(
            ["pbcopy"],
            stdin=subprocess.PIPE,
            close_fds=True
        )
        p.communicate(input=text.encode())

    else:
        # Linux: try xclip → xsel
        try:
            p = subprocess.Popen(
                ["xclip", "-selection", "clipboard"],
                stdin=subprocess.PIPE,
                close_fds=True
            )
            p.communicate(input=text.encode())
        except FileNotFoundError:
            try:
                p = subprocess.Popen(
                    ["xsel", "--clipboard", "--input"],
                    stdin=subprocess.PIPE,
                    close_fds=True
                )
                p.communicate(input=text.encode())
            except FileNotFoundError:
                raise RuntimeError(
                    "No clipboard utility found (install xclip or xsel)."
                )
                
class App:
    def __init__(self):
        self.model_schema = DynamicObject()
        self.item_list = []
        self.generated_json_str = ""
    
    def add_property(self, property: str, default_value = None):
        self.model_schema.add_property(property, default_value)
        for item in self.item_list:
            item[property] = default_value
        self.generate_json()
    
    def delete_property(self, property: str):
        self.model_schema.remove_property(property)
        for item in self.item_list:
            del item[property]
        self.generate_json()

    def is_property_exist(self, property: str):
        return property in self.model_schema.keys()
    
    def reset_model(self):
        self.model_schema = DynamicObject()
        self.item_list = []
        self.generate_json()

    
    def add_item(self):
        new_item = self.model_schema.to_dict()
        self.item_list.append(new_item)
        self.generate_json()
    
    def delete_item(self, idx: int):
        self.item_list.pop(idx)
        self.generate_json()

    def update_item_value(self, idx: int, property: str, value = None):
        self.item_list[idx][property] = value
        self.generate_json()
    
    def clear_item_value(self, idx: int):
        for key in self.item_list[idx]:
            self.item_list[idx][key] = getattr(self.model_schema, key)
        self.generate_json()

    def generate_json(self):
        self.generated_json_str = dumps(self.item_list, indent=4, ensure_ascii=False)
    
    def copy_to_clipboard(self):
        copy2clip(self.generated_json_str)
    
    def save_json(self, filename="dynamic_object.json"):
        with open(filename, "w", encoding="utf-8") as f:
            dump(self.generated_json_str, f, indent=4, ensure_ascii=False)
        return filename
    
    def import_schema(self, file_path: str):
        imported_schema = DynamicObject()
        with open(file_path, "r", encoding="utf-8") as f:
            data = load(f)
            for key,value in data.items():
                imported_schema.add_property(key, value)
        if not imported_schema.is_empty():
            self.item_list = []
            self.model_schema = imported_schema
            self.generate_json()
            
    def export_schema(self, filename="schema.json"):
        with open(filename, "w", encoding="utf-8") as f:
            dump(self.model_schema.to_dict(), f, indent=4, ensure_ascii=False)