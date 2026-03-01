from enum import Enum

class TypeHint(Enum):
    STRING = "str"
    INT = "int"
    FLOAT = "float"
    BOOL = "bool"
    OBJECT = "object"
    ENUM = "enum"
    FILE_PATH = "file_path"
    NIL = "unknown"