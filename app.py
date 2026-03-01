from object import DynamicObject
from json import dump, dumps, load, JSONDecodeError
import subprocess, platform
from utils.type_hint import TypeHint
from utils.tool import is_file_path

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

    def get_prop_order(self):
        return self.model_schema.to_dict().keys()

    def add_property(self, prop: str, default_value = None):
        self.model_schema.add_property(prop, default_value)
        for item in self.item_list:
            item[prop] = default_value
        self.generate_json()

    def delete_property(self, prop: str):
        self.model_schema.remove_property(prop)
        for item in self.item_list:
            del item[prop]
        self.generate_json()

    def delete_properties(self, prop_indexes: list[int]):
        properties = self.model_schema.remove_prop_from_indexes(prop_indexes)
        for item in self.item_list:
            for prop in properties:
                del item[prop]
        self.generate_json()
        return properties

    def move_prop_up(self, prop_indexes: list[int]):
        self.model_schema.move_prop_up(prop_indexes)
        self._move_item_list_prop()

    def move_prop_down(self, prop_indexes: list[int]):
        self.model_schema.move_prop_down(prop_indexes)
        self._move_item_list_prop()

    def _move_item_list_prop(self):
        new_order = list(self.get_prop_order())

        for i, old_item in enumerate(self.item_list):
            self.item_list[i] = {prop: old_item[prop] for prop in new_order}
     
        self.generate_json()

    def is_property_exist(self, prop: str):
        return prop in self.model_schema.keys()
    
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

    def update_item_value(self, idx: int, prop: str, value = None):
        self.item_list[idx][prop] = value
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
            
    def export_schema(self, filename="schema.json", with_type_hint: bool = False):
        with open(filename, "w", encoding="utf-8") as f:
            dump(self.model_schema.to_dict(), f, indent=4, ensure_ascii=False)

    def get_type_hint(self, value) -> TypeHint:
        if value != "":
            # 1. Check for bool
            if value.lower() in ("true", "false"):
                return TypeHint.BOOL

            # 2. Check for int
            try:
                int(value)
                return TypeHint.INT
            except ValueError:
                pass

            # 3. Check for float
            try:
                float(value)
                return TypeHint.FLOAT
            except ValueError:
                pass
            
            if is_file_path(value):
                return TypeHint.FILE_PATH
                
            return TypeHint.STRING
        return TypeHint.NIL