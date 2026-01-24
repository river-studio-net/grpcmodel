import protogen
from protoc_gen_grpcmodel.protoc_ast import *
from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel.utils import (
    field_default_argument_with_imports,
    protobuf_type_to_python_type_with_imports,
)
from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel.utils.imports_system import (
    print_imports,
    register_from_import,
)
from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel.utils.file_helpers import (
    emit_block,
    emit_line,
    emit_package_init,
    tree_contain_type,
)


INDENT = "    "
FIELD_PATTERN = """{name}: {type} = {field_ctor}({default}, description="{description}")"""
ENUM_VALUE_PATTERN = "{name} = {value}"
MESSAGE_HEADER_PATTERN = "class {name}({base}):"
ENUM_HEADER_PATTERN = "class {name}({base}):"
ONEOF_HEADER_PATTERN = "oneof {name}:"
SERVICE_HEADER_PATTERN = "class {name}:"
METHOD_PATTERN = "def {name}(self, {args}) -> {return_type}: ..."


class GRPCModelProtogenVisitorWrapper(VisitorInterface[list[protogen.GeneratedFile]]):
    def __init__(self, plugin: protogen.Plugin):
        self.plugin: protogen.Plugin = plugin
        self._context_depth: int = 0
    
    def visit_package(self, node: PackageDescriptor, **kwargs) -> list[protogen.GeneratedFile]:
        return self._visit_package(node, file=kwargs.get("file"))

    def visit_file(self, node: FileDescriptor, **kwargs) -> protogen.GeneratedFile:
        return self._visit_file(node, file=kwargs.get("file"))

    def visit_message(self, node: MessageDescriptor, **kwargs) -> None:
        return self._visit_message(node, file=kwargs.get("file"))

    def visit_enum(self, node: EnumDescriptor, **kwargs) -> None:
        return self._visit_enum(node, file=kwargs.get("file"))

    def visit_oneof(self, node: OneofDescriptor, **kwargs) -> None:
        return self._visit_oneof(node, file=kwargs.get("file"))
    
    def visit_field(self, node: FieldDescriptor, **kwargs) -> None:
        return self._visit_field(node, file=kwargs.get("file"))

    def visit_service(self, node: ServiceDescriptor, **kwargs) -> None:
        return self._visit_service(node, file=kwargs.get("file"))

    def visit_method(self, node: MethodDescriptor, **kwargs) -> None:
        return self._visit_method(node, file=kwargs.get("file"))

    def visit_enum_value(self, node: EnumValueDescriptor, **kwargs) -> None:
        return self._visit_enum_value(node, file=kwargs.get("file"))


class GRPCModelProtogenVisitor(GRPCModelProtogenVisitorWrapper):
    def tree_contain_type(self, node: Descriptor, type: type) -> bool:
        """Check if the node has a child of the given type."""
        return tree_contain_type(node, type)

    def emit_line(self, file: protogen.GeneratedFile, line: str) -> None:
        emit_line(self, file, line, indent_unit=INDENT)

    def emit_block(self, file: protogen.GeneratedFile, header: str, node: Descriptor) -> None:
        emit_block(self, file, header, node, indent_unit=INDENT)
    
    def _visit_package(self, node: PackageDescriptor, *, file: protogen.GeneratedFile) -> list[protogen.GeneratedFile]:
        files: list[protogen.GeneratedFile] = []
        for child in node.children:
            if not isinstance(child, FileDescriptor):
                raise NotImplementedError(f"PackageDescriptor children must be FileDescriptor, got {type(child)}")
            
            file: protogen.GeneratedFile = self.plugin.new_generated_file(
                name=child.name.replace(".proto", ".py"),
                py_import_path=child.protogen_descriptor.py_import_path,
            )
            files.append(self.visit(child, file=file))
        package_init = emit_package_init(self.plugin, node)
        if package_init is not None:
            files.append(package_init)
        return files
    
    def _visit_file(self, node: FileDescriptor, *, file: protogen.GeneratedFile) -> protogen.GeneratedFile:
        file.P(f"# package {node._parent.name}")
        file.P()
        file.print_import()
        for child in node.children:
            file.P()
            file.P()
            self.visit(child, file=file)
        print_imports(file)
        file.P()
        return file

    def _visit_field(self, node: FieldDescriptor, *, file: protogen.GeneratedFile) -> None:
        field_type = protobuf_type_to_python_type_with_imports(node.protogen_descriptor, file)
        field_default = field_default_argument_with_imports(node.protogen_descriptor, file)
        register_from_import(file, "grpcmodel", "Field")
        field_ctor = "Field"
        self.emit_line(
            file,
            FIELD_PATTERN.format(
                name=node.python_name,
                type=field_type,
                field_ctor=field_ctor,
                default=field_default,
                description=node.description,
            ),
        )
    
    def _visit_method(self, node: MethodDescriptor, *, file: protogen.GeneratedFile) -> None:
        register_from_import(file, "typing", "Any")
        return_type = "Any"
        self.emit_line(
            file,
            METHOD_PATTERN.format(
                name=node.name,
                args="*args, **kwargs",
                return_type=return_type,
            ),
        )
    
    def _visit_message(self, node: MessageDescriptor, *, file: protogen.GeneratedFile) -> None:
        register_from_import(file, "grpcmodel", "GRPCModel")
        self.emit_block(file, MESSAGE_HEADER_PATTERN.format(name=node.name, base="GRPCModel"), node)
    
    def _visit_enum(self, node: EnumDescriptor, *, file: protogen.GeneratedFile) -> None:
        register_from_import(file, "enum", "Enum")
        self.emit_block(file, ENUM_HEADER_PATTERN.format(name=node.name, base="Enum"), node)

    def _visit_oneof(self, node: OneofDescriptor, *, file: protogen.GeneratedFile) -> None:
        self.emit_block(file, ONEOF_HEADER_PATTERN.format(name=node.name), node)
    
    def _visit_service(self, node: ServiceDescriptor, *, file: protogen.GeneratedFile) -> None:
        self.emit_block(file, SERVICE_HEADER_PATTERN.format(name=node.name), node)
    
    def _visit_enum_value(self, node: EnumValueDescriptor, *, file: protogen.GeneratedFile) -> None:
        self.emit_line(file, ENUM_VALUE_PATTERN.format(name=node.name, value=node.value))
