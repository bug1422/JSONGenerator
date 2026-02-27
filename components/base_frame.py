import tkinter as tk
from app import App
from util import get_event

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