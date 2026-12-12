from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path.cwd()
items = ["app.py", "requirements.txt", "Procfile", "templates", "static", "README.md"]

with ZipFile("deploy-linux.zip", "w", ZIP_DEFLATED) as z:
    for item in items:
        path = root / item
        if path.is_file():
            z.write(path, path.relative_to(root).as_posix())
        elif path.is_dir():
            for file in path.rglob("*"):
                if file.is_file():
                    z.write(file, file.relative_to(root).as_posix())

print("ZIP created successfully.")
