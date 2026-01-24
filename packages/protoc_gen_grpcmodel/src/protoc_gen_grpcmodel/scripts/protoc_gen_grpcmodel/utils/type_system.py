import protogen
from protogen import Kind, Cardinality, Field, PyIdent

from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel.utils.imports_system import (
    register_from_import,
    resolve_any,
)


NATIVE_INT_TYPES = {
    Kind.INT32: "int",
    Kind.SINT32: "int",
    Kind.SFIXED32: "int",
    Kind.UINT32: "int",
    Kind.FIXED32: "int",
    Kind.INT64: "int",
    Kind.SINT64: "int",
    Kind.SFIXED64: "int",
    Kind.UINT64: "int",
    Kind.FIXED64: "int",
}

NATIVE_FLOAT_TYPES = {
    Kind.DOUBLE: "float",
    Kind.FLOAT: "float",
}

NATIVE_TYPES = NATIVE_INT_TYPES | NATIVE_FLOAT_TYPES | {
    Kind.BOOL: "bool",
    Kind.STRING: "str",
    Kind.BYTES: "bytes",
}


def protobuf_type_to_py_ident(field: Field) -> PyIdent:
    """Convert protobuf field type to Python identifier."""
    if field.kind == Kind.MESSAGE and field.message:
        return field.message.py_ident
    elif field.kind == Kind.ENUM and field.enum:
        return field.enum.py_ident


def resolve_identifier_reference(identifier: PyIdent, file: protogen.GeneratedFile) -> str:
    """Resolve the identifier reference and register imports as needed."""
    target_module = identifier.py_import_path._path
    current_module = file._py_import_path._path
    target_package = target_module.rsplit(".", 1)[0] if "." in target_module else ""
    current_package = current_module.rsplit(".", 1)[0] if "." in current_module else ""

    if target_package and current_package and target_package != current_package:
        file._imports.add(protogen.PyImportPath(target_package))
        return f"{target_package}.{identifier.py_name}"
    else:
        return file.qualified_py_ident(identifier)


def resolve_identifier_imports(identifier: PyIdent, file: protogen.GeneratedFile) -> str:
    """Resolve the identifier import path for a type annotation."""
    reference = resolve_identifier_reference(identifier, file)
    target_module = identifier.py_import_path._path
    current_module = file._py_import_path._path
    target_package = target_module.rsplit(".", 1)[0] if "." in target_module else ""
    current_package = current_module.rsplit(".", 1)[0] if "." in current_module else ""

    if target_package and current_package and target_package != current_package:
        return reference
    return f'"{reference}"'


def resolve_map_types(field: Field, file: protogen.GeneratedFile) -> str:
    key_field = field.map_key()
    value_field = field.map_value()
    if key_field and value_field:
        key_type = protobuf_type_to_python_type_with_imports(key_field, file)
        value_type = protobuf_type_to_python_type_with_imports(value_field, file)
        return f"dict[{key_type}, {value_type}]"
    return f"dict[str, {resolve_any(file)}]"


def protobuf_type_to_python_type_with_imports(
    field: Field,
    file: protogen.GeneratedFile,
) -> str:
    """Extract the protobuf field type and convert it to Python type annotation.
    Resolves in the file the imports for the type if it's a message or enum.
    """
    base_type: str | None = "int" if field.kind == Kind.ENUM else None
    if py_ident := protobuf_type_to_py_ident(field):
        base_type = resolve_identifier_imports(py_ident, file)
    elif native_kind := NATIVE_TYPES.get(field.kind):
        base_type = native_kind
    if base_type is None:
        base_type = resolve_any(file)
    if field.cardinality == Cardinality.REPEATED:
        return resolve_map_types(field, file) if field.is_map() else f"list[{base_type}]"
    return f"{base_type} | None"
