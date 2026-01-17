'''grpcmodel plugin for protogen protoc.'''

import protogen
from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel import protoc_gen_grpcmodel


def _protobuf_type_to_python_type(field: protogen.Field) -> str:
    """Convert protobuf field type to Python type annotation."""
    kind = field.kind
    cardinality = field.cardinality
    
    # Map protobuf types to Python types
    type_map = {
        protogen.Kind.DOUBLE: "float",
        protogen.Kind.FLOAT: "float",
        protogen.Kind.INT64: "int",
        protogen.Kind.UINT64: "int",
        protogen.Kind.INT32: "int",
        protogen.Kind.FIXED64: "int",
        protogen.Kind.FIXED32: "int",
        protogen.Kind.BOOL: "bool",
        protogen.Kind.STRING: "str",
        protogen.Kind.BYTES: "bytes",
        protogen.Kind.UINT32: "int",
        protogen.Kind.SFIXED32: "int",
        protogen.Kind.SFIXED64: "int",
        protogen.Kind.SINT32: "int",
        protogen.Kind.SINT64: "int",
    }
    
    base_type: str
    if kind == protogen.Kind.MESSAGE:
        # Reference to another message type
        if field.message:
            base_type = field.message.py_ident.py_name
        else:
            base_type = "Any"  # Fallback
    elif kind == protogen.Kind.ENUM:
        # Reference to enum type
        if field.enum:
            base_type = field.enum.py_ident.py_name
        else:
            base_type = "int"  # Fallback
    elif kind in type_map:
        base_type = type_map[kind]
    else:
        base_type = "Any"
    
    # Handle repeated fields (lists)
    if cardinality == protogen.Cardinality.REPEATED:
        if field.is_map():
            # Map fields: Dict[key_type, value_type]
            key_field = field.map_key()
            value_field = field.map_value()
            if key_field and value_field:
                key_type = _protobuf_type_to_python_type(key_field)
                value_type = _protobuf_type_to_python_type(value_field)
                return f"dict[{key_type}, {value_type}]"
            return "dict[str, Any]"
        else:
            return f"list[{base_type}]"
    
    # Handle optional fields (proto3 implicit optional)
    # In proto3, all fields are optional by default
    return f"{base_type} | None"


def _format_default_value(field: protogen.Field) -> str:
    """Render the protobuf default value as a Python literal code string."""
    default = field.proto.default_value
    kind = field.kind

    # Boolean
    if kind == protogen.Kind.BOOL:
        return "True" if str(default).lower() == "true" else "False"

    # Integers
    int_kinds = {
        protogen.Kind.INT32,
        protogen.Kind.SINT32,
        protogen.Kind.SFIXED32,
        protogen.Kind.UINT32,
        protogen.Kind.FIXED32,
        protogen.Kind.INT64,
        protogen.Kind.SINT64,
        protogen.Kind.SFIXED64,
        protogen.Kind.UINT64,
        protogen.Kind.FIXED64,
    }
    if kind in int_kinds:
        return str(int(default))

    # Floats / doubles (handle special values)
    float_kinds = {protogen.Kind.FLOAT, protogen.Kind.DOUBLE}
    if kind in float_kinds:
        text = str(default).lower()
        if text in {"nan"}:
            return "float('nan')"
        if text in {"inf", "infinity"}:
            return "float('inf')"
        if text in {"-inf", "-infinity"}:
            return "float('-inf')"
        return repr(float(default))

    # Enums
    if kind == protogen.Kind.ENUM and field.enum is not None:
        value_name = str(default)
        for value in field.enum.values:
            if value.proto.name == value_name:
                value_name = value.py_ident.py_name
                break
        return f"{field.enum.py_ident.py_name}.{value_name}"

    # Bytes
    if kind == protogen.Kind.BYTES:
        try:
            return repr(default.encode("utf-8"))
        except Exception:
            return repr(bytes(str(default), "utf-8", errors="ignore"))

    # Strings and fallback
    return repr(default)


def _implicit_default_value(field: protogen.Field) -> str:
    """Return the implicit protobuf default for the field kind."""
    kind = field.kind

    # Scalars
    int_kinds = {
        protogen.Kind.INT32,
        protogen.Kind.SINT32,
        protogen.Kind.SFIXED32,
        protogen.Kind.UINT32,
        protogen.Kind.FIXED32,
        protogen.Kind.INT64,
        protogen.Kind.SINT64,
        protogen.Kind.SFIXED64,
        protogen.Kind.UINT64,
        protogen.Kind.FIXED64,
    }
    float_kinds = {protogen.Kind.FLOAT, protogen.Kind.DOUBLE}

    if kind in int_kinds:
        return "0"
    if kind in float_kinds:
        return "0.0"
    if kind == protogen.Kind.BOOL:
        return "False"
    if kind == protogen.Kind.STRING:
        return "''"
    if kind == protogen.Kind.BYTES:
        return "b''"

    # Enums: default is the first value (number 0)
    if kind == protogen.Kind.ENUM and field.enum is not None and field.enum.values:
        first_value = field.enum.values[0].py_ident.py_name
        return f"{field.enum.py_ident.py_name}.{first_value}"

    # Messages and unknowns default to None
    return "None"


def _field_default_argument(field: protogen.Field) -> str:
    """Return the Field(...) argument expressing the correct default."""
    # Repeated/map fields should default to empty collections
    if field.cardinality == protogen.Cardinality.REPEATED:
        return "default_factory=dict" if field.is_map() else "default_factory=list"

    # Explicit proto default
    try:
        has_default = field.proto.HasField("default_value")
    except Exception:
        has_default = False
    if has_default:
        try:
            literal = _format_default_value(field)
            return f"default={literal}"
        except Exception:
            # Fallback to None if something goes wrong when formatting
            return "default=None"

    # No explicit default; fall back to implicit protobuf defaults by kind
    implicit_default = _implicit_default_value(field)
    return f"default={implicit_default}"


def _get_field_descriptor_code(field: protogen.Field) -> str:
    """Generate code to get the field descriptor from the DESCRIPTOR."""
    return f"DESCRIPTOR.fields_by_name['{field.proto.name}']"


def main():
    opts = protogen.Options()
    opts.run(protoc_gen_grpcmodel)

if __name__ == "__main__":
    main()