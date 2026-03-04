import os
import shutil

path = r"C:\Users\rohit\AppData\Roaming\Python\Python313\site-packages\jose.py"
if os.path.exists(path):
    os.remove(path)
    print(f"Removed {path}")
else:
    print(f"{path} not found")

# Also check for jose directory
dir_path = r"C:\Users\rohit\AppData\Roaming\Python\Python313\site-packages\jose"
if os.path.exists(dir_path) and os.path.isdir(dir_path):
    # Check if it has an __init__.py and if it's the wrong one
    # But usually python-jose is a directory.
    # If the user has a jose.py file it shadows the directory.
    pass
