import protogen
from protogen import Kind, Cardinality, Field
from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel.utils.type_system import (
    NATIVE_INT_TYPES,
    NATIVE_FLOAT_TYPES,
    resolve_identifier_reference,
)


def format_default_value(field: Field) -> str:
    """Render the protobuf default value as a Python literal code string."""
    default = field.proto.default_value
    kind = field.kind

    if kind == Kind.BOOL:
        return "True" if str(default).lower() == "true" else "False"

    if kind in NATIVE_INT_TYPES:
        return str(int(default))

    if kind in NATIVE_FLOAT_TYPES:
        text = str(default).lower()
        if text in {"nan"}:
            return "float('nan')"
        if text in {"inf", "infinity"}:
            return "float('inf')"
        if text in {"-inf", "-infinity"}:
            return "float('-inf')"
        return repr(float(default))

    if kind == Kind.ENUM and field.enum is not None:
        value_name = str(default)
        for value in field.enum.values:
            if value.proto.name == value_name:
                value_name = value.py_ident.py_name
                break
        return f"{field.enum.py_ident.py_name}.{value_name}"

    if kind == Kind.BYTES:
        try:
            return repr(default.encode("utf-8"))
        except Exception:
            return repr(bytes(str(default), "utf-8", errors="ignore"))

    return repr(default)


def format_default_value_with_imports(field: Field, file: protogen.GeneratedFile) -> str:
    """Render the protobuf default value with qualified identifiers."""
    if field.kind == Kind.ENUM and field.enum is not None:
        value_name = str(field.proto.default_value)
        for value in field.enum.values:
            if value.proto.name == value_name:
                value_name = value.proto.name
                break
        enum_ref = resolve_identifier_reference(field.enum.py_ident, file)
        return f"{enum_ref}.{value_name}"
    return format_default_value(field)


def implicit_default_value(field: Field) -> str:
    """Return the implicit protobuf default for the field kind."""
    kind = field.kind

    if kind in NATIVE_INT_TYPES:
        return "0"
    if kind in NATIVE_FLOAT_TYPES:
        return "0.0"
    if kind == Kind.BOOL:
        return "False"
    if kind == Kind.STRING:
        return "''"
    if kind == Kind.BYTES:
        return "b''"

    if kind == Kind.ENUM and field.enum and field.enum.values:
        return field.enum.values[0].py_ident.py_name

    return "None"


def implicit_default_value_with_imports(field: Field, file: protogen.GeneratedFile) -> str:
    """Return the implicit default with qualified identifiers."""
    if field.kind == Kind.ENUM and field.enum and field.enum.values:
        enum_ref = resolve_identifier_reference(field.enum.py_ident, file)
        return f"{enum_ref}.{field.enum.values[0].proto.name}"
    return implicit_default_value(field)


def field_default_argument(field: Field) -> str:
    """Return the Field(...) argument expressing the correct default."""
    if field.cardinality == Cardinality.REPEATED:
        return "default_factory=dict" if field.is_map() else "default_factory=list"

    try:
        has_default = field.proto.HasField("default_value")
    except Exception:
        has_default = False
    if has_default:
        try:
            literal = format_default_value(field)
            return f"default={literal}"
        except Exception:
            return "default=None"

    implicit_default = implicit_default_value(field)
    return f"default={implicit_default}"


def field_default_argument_with_imports(
    field: Field,
    file: protogen.GeneratedFile,
) -> str:
    """Return the Field(...) argument with qualified identifiers."""
    if field.cardinality == Cardinality.REPEATED:
        return "default_factory=dict" if field.is_map() else "default_factory=list"

    try:
        has_default = field.proto.HasField("default_value")
    except Exception:
        has_default = False
    if has_default:
        try:
            literal = format_default_value_with_imports(field, file)
            return f"default={literal}"
        except Exception:
            return "default=None"

    implicit_default = implicit_default_value_with_imports(field, file)
    return f"default={implicit_default}"
