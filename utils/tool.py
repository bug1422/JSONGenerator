import re

def get_event(key, kwargs: dict, fallback = None):
    if fallback is None:
        fallback = lambda *a, **kw: None
    return kwargs.pop(key, fallback)

file_path_pattern = r'^([A-Za-z]:\\|\/)?(?:[^\\\/:*?"<>|\r\n]+[\\\/])*[^\\\/:*?"<>|\r\n]+\.[A-Za-z0-9]+$'
def is_file_path(value):
    return re.match(file_path_pattern, value)

file_pattern = r'(?:^|[\\/])([^\\/]+?\.[A-Za-z0-9]+)$'
def get_filename(value):
    match = re.search(file_pattern, value)
    if match:
        return match.group(1)
    return ""