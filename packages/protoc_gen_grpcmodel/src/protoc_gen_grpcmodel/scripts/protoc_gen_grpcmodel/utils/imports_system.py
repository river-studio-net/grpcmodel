"""
The best practice is to organize files into directories that mirror the package name.
https://buf.build/docs/reference/protobuf-files-and-packages/#packages:~:text=So%20the%20best%20practice%20here%20is%20simple%3A%20organize%20files%20into%20directories%20that%20mirror%20the%20package%20name.
"""
import protogen
from protogen import PyImportPath
import sys


def grpcmodel_import(filename: str, package: str) -> PyImportPath:
    """this function is used to generate the import path for the generated files requests.
    When the plugin is initialized, it is passed the filename and package of the file requests,
    and in turn, it is used to resolve the import paths for the generated files.

    Args:
        filename (str): the filename of the file requests.
        package (str): the package of the file requests.

    Returns:
        PyImportPath: the python import path for the generation request.
    """
    sys.stderr.write(f"filename: {filename}\n")
    sys.stderr.write(f"package: {package}\n")
    py_filename = filename.replace(".proto", "").replace("/", ".").lower()
    if package and f"{package}/" not in filename:
        return PyImportPath(f'{package.lower()}.{py_filename}')
    return PyImportPath(py_filename)


def register_from_import(file: protogen.GeneratedFile, module: str, name: str) -> None:
    from_imports = getattr(file, "_grpcmodel_from_imports", None)
    if not from_imports:
        from_imports = {}
        setattr(file, "_grpcmodel_from_imports", from_imports)
    from_imports.setdefault(module, set()).add(name)


def resolve_any(file: protogen.GeneratedFile) -> str:
    register_from_import(file, "typing", "Any")
    return "Any"


def print_imports(file: protogen.GeneratedFile) -> None:
    """Insert collected imports at the import mark."""
    from_imports = getattr(file, "_grpcmodel_from_imports", {})
    import_lines: list[str] = []
    for module in sorted(from_imports.keys()):
        names = sorted(from_imports[module])
        if names:
            import_lines.append(f"from {module} import {', '.join(names)}")

    for import_path in sorted(file._imports, key=lambda p: p._path):
        if import_path._path in from_imports:
            continue
        import_lines.append(f"import {import_path._path}")

    if not import_lines:
        return

    if file._import_mark > -1:
        file._buf[file._import_mark:file._import_mark] = import_lines + [""]
        file._import_mark = -1
    else:
        for line in import_lines:
            file.P(line)
