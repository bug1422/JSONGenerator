import tkinter as tk
from app import App
from utils.tool import get_event
from functools import wraps

def app_update(func):
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        result = func(self, *args, **kwargs)
        if hasattr(self, "on_update") and callable(self.on_update):
            self.on_update()
        return result
    return wrapper

class AppFrame(tk.Frame):
    def __init__(self, app, parent, *args, **kwargs):
        self.get_events(kwargs)
        super().__init__(parent, *args, kwargs)
        self.app: App = app
        
    def get_events(self, kwargs):
        self.on_update = get_event("on_update", kwargs)
    
class AppLabelFrame(AppFrame):
    def __init__(self, app, parent, *args, **kwargs):
        super().__init__(app, parent, *args, **kwargs)