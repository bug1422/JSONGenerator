def get_event(key, kwargs: dict, fallback = None):
    if fallback is None:
        fallback = lambda *a, **kw: None
    return kwargs.pop(key, fallback)