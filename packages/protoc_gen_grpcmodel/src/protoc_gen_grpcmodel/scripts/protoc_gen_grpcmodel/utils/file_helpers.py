import contextlib
from typing import Generator, TYPE_CHECKING, Any

import protogen

if TYPE_CHECKING:
    import protoc_gen_grpcmodel.protoc_ast as protogen_ast


def tree_contain_type(node: "protogen_ast.Descriptor", type: type) -> bool:
    """Check if the node has a child of the given type."""
    if isinstance(node, type):
        return True
    if not node.children:
        return False
    return any(tree_contain_type(child, type) for child in node.children)


def emit_line(
    visitor: object,
    file: protogen.GeneratedFile,
    line: str,
    *,
    indent_unit: str,
) -> None:
    with context_indent(visitor, file, indent_unit=indent_unit):
        file.P(line)


def emit_block(
    visitor: object,
    file: protogen.GeneratedFile,
    header: str,
    node: "protogen_ast.Descriptor",
    *,
    indent_unit: str,
) -> None:
    with context_indent(visitor, file, indent_unit=indent_unit, prepend=header):
        if node.children:
            for child in node.children:
                child.visit(visitor, file=file)
        else:
            emit_line(visitor, file, "...", indent_unit=indent_unit)


def emit_package_init(
    plugin: protogen.Plugin,
    node: "protogen_ast.PackageDescriptor",
) -> protogen.GeneratedFile | None:
    if not node.name:
        return

    exports_by_module = collect_package_exports(node)
    if not exports_by_module:
        return

    init_file = create_package_init_file(plugin, node)
    all_exports = emit_package_exports(init_file, exports_by_module)
    emit_package_all_exports(init_file, all_exports)
    return init_file


def collect_package_exports(node: "protogen_ast.PackageDescriptor") -> dict[str, list[str]]:
    exports_by_module: dict[str, list[str]] = {}
    for child in node.children:
        if not _is_file_descriptor(child):
            continue
        module_suffix = module_suffix_for_package(node.name, child.protogen_descriptor.py_import_path._path)
        for exported in child.enums + child.messages + child.services:
            exports_by_module.setdefault(module_suffix, []).append(exported.name)
    return exports_by_module


def module_suffix_for_package(package_name: str, module_path: str) -> str:
    if module_path == package_name:
        return ""
    if module_path.startswith(f"{package_name}."):
        return module_path[len(package_name) + 1 :]
    return module_path


def create_package_init_file(
    plugin: protogen.Plugin,
    node: "protogen_ast.PackageDescriptor",
) -> protogen.GeneratedFile:
    init_path = package_init_path(node.name)
    init_file = plugin.new_generated_file(
        name=init_path,
        py_import_path=protogen.PyImportPath(node.name.lower()),
    )
    init_file.P(f"# package {node.name}")
    init_file.P()
    return init_file


def package_init_path(package_name: str) -> str:
    return f"{package_name.lower().replace('.', '/')}/__init__.py"


def emit_package_exports(
    init_file: protogen.GeneratedFile,
    exports_by_module: dict[str, list[str]],
) -> list[str]:
    all_exports: list[str] = []
    for module_suffix in sorted(exports_by_module.keys()):
        if not module_suffix:
            continue
        exports = sorted(set(exports_by_module[module_suffix]))
        if exports:
            init_file.P(f"from .{module_suffix} import {', '.join(exports)}")
            all_exports.extend(exports)
    return all_exports


def emit_package_all_exports(
    init_file: protogen.GeneratedFile,
    exports: list[str],
) -> None:
    if not exports:
        return
    deduped = sorted(set(exports))
    init_file.P()
    init_file.P(f"__all__ = {deduped!r}")
    init_file.P()


def _is_file_descriptor(node: Any) -> bool:
    try:
        from protoc_gen_grpcmodel.protoc_ast import FileDescriptor
    except Exception:
        return False
    return isinstance(node, FileDescriptor)


@contextlib.contextmanager
def context_indent(
    visitor,
    file: protogen.GeneratedFile,
    *,
    indent_unit: str,
    prepend: str = "",
) -> Generator[None, None, None]:
    indent_level = visitor._context_depth * len(indent_unit)
    initial_indent = file.set_indent(indent_level)
    if prepend:
        file.P(prepend)
    visitor._context_depth += 1
    yield
    visitor._context_depth -= 1
    file.set_indent(initial_indent)
