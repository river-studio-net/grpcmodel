"""An AST Representation of a Google Protobuf Descriptor.
Based on the analysis presented at 
https://github.com/lyft/protoc-gen-star?tab=readme-ov-file#hierarchy.
"""

from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel.utils import field_default_argument
from protogen import Method, EnumValue, Field, OneOf, Enum, Message, Service, File


ProtogenNode = Method | EnumValue | Field | OneOf | Enum | Message | Service | File


class Descriptor[T]:
    def __init__(self, name: str, *, protogen_descriptor: ProtogenNode):
        self.name: str = name
        self.protogen_descriptor: ProtogenNode = protogen_descriptor
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name})"
    
    def __repr__(self) -> str:
        return self.__str__()
    
    def to_string(self, indent_levels: int = 0) -> str:
        return " " * 4 * indent_levels + str(self) + "\n" + "\n".join([child.to_string(indent_levels + 1) for child in self.children])

    @property
    def children(self) -> list["Descriptor"]:
        raise NotImplementedError("Children are not implemented for this descriptor")

    def visit(self, visitor: "VisitorInterface[T]", **kwargs) -> T:
        return visitor.visit(self, **kwargs)


class PackageDescriptor(Descriptor):
    def __init__(self, name: str, *, protogen_descriptor: File):
        super().__init__(name=name, protogen_descriptor=protogen_descriptor)
        self._files: list["FileDescriptor"] = []

    @property
    def files(self) -> list["FileDescriptor"]:
        return self._files
    
    @files.setter
    def files(self, files: list["FileDescriptor"]) -> None:
        self._files = files
    
    @property
    def children(self) -> list[Descriptor]:
        return self.files


class FileDescriptor(Descriptor):
    def __init__(self, name: str, *, protogen_descriptor: File, parent: "PackageDescriptor"):
        super().__init__(name=name, protogen_descriptor=protogen_descriptor)
        self._parent: "PackageDescriptor" = parent
        parent.files.append(self)
        self._messages: list["MessageDescriptor"] = []
        self._enums: list["EnumDescriptor"] = []
        self._services: list["ServiceDescriptor"] = []

    @property
    def messages(self) -> list["MessageDescriptor"]:
        return self._messages
    
    @messages.setter
    def messages(self, messages: list["MessageDescriptor"]) -> None:
        self._messages = messages
    
    @property
    def enums(self) -> list["EnumDescriptor"]:
        return self._enums
    
    @enums.setter
    def enums(self, enums: list["EnumDescriptor"]) -> None:
        self._enums = enums
    
    @property
    def services(self) -> list["ServiceDescriptor"]:
        return self._services
    
    @services.setter
    def services(self, services: list["ServiceDescriptor"]) -> None:
        self._services = services
    
    @property
    def children(self) -> list[Descriptor]:
        return self.enums + self.messages + self.services


class MessageDescriptor(Descriptor):
    def __init__(self, name: str, *, protogen_descriptor: Message, parent: "MessageDescriptor | FileDescriptor"):
        super().__init__(name=name, protogen_descriptor=protogen_descriptor)
        self._parent: "MessageDescriptor | FileDescriptor" = parent
        parent.messages.append(self)
        self._fields: list["FieldDescriptor"] = []
        self._oneof_decls: list["OneofDescriptor"] = []
        self._messages: list["MessageDescriptor"] = []
        self._enums: list["EnumDescriptor"] = []
   
    @property
    def fields(self) -> list["FieldDescriptor"]:
        return self._fields
    
    @fields.setter
    def fields(self, fields: list["FieldDescriptor"]) -> None:
        self._fields = fields
    
    @property
    def oneof_decls(self) -> list["OneofDescriptor"]:
        return self._oneof_decls
    
    @oneof_decls.setter
    def oneof_decls(self, oneof_decls: list["OneofDescriptor"]) -> None:
        self._oneof_decls = oneof_decls
    
    @property
    def messages(self) -> list["MessageDescriptor"]:
        return self._messages
    
    @messages.setter
    def messages(self, messages: list["MessageDescriptor"]) -> None:
        self._messages = messages
    
    @property
    def enums(self) -> list["EnumDescriptor"]:
        return self._enums
    
    @enums.setter
    def enums(self, enums: list["EnumDescriptor"]) -> None:
        self._enums = enums
    
    @property
    def children(self) -> list[Descriptor]:
        return self.fields + self.oneof_decls + self.messages + self.enums


class EnumDescriptor(Descriptor):
    def __init__(self, name: str, *, protogen_descriptor: Enum, parent: "MessageDescriptor | FileDescriptor"):
        super().__init__(name=name, protogen_descriptor=protogen_descriptor)
        self._parent: "MessageDescriptor | FileDescriptor" = parent
        parent.enums.append(self)
        self._values: list["EnumValueDescriptor"] = []
   
    @property
    def values(self) -> list["EnumValueDescriptor"]:
        return self._values
    
    @values.setter
    def values(self, values: list["EnumValueDescriptor"]) -> None:
        self._values = values
    
    @property
    def children(self) -> list[Descriptor]:
        return self.values


class EnumValueDescriptor(Descriptor):
    def __init__(self, name: str, *, protogen_descriptor: EnumValue, parent: "EnumDescriptor"):
        super().__init__(name=name, protogen_descriptor=protogen_descriptor)
        self._parent: "EnumDescriptor" = parent
        parent.values.append(self)
    
    @property
    def children(self) -> list[Descriptor]:
        return []
    
    @property
    def value(self) -> int:
        return self.protogen_descriptor.proto.number


class OneofDescriptor(Descriptor):
    def __init__(self, name: str, *, protogen_descriptor: OneOf, parent: "MessageDescriptor"):
        super().__init__(name=name, protogen_descriptor=protogen_descriptor)
        self._parent: "MessageDescriptor" = parent
        parent.oneof_decls.append(self)
        self._fields: list["FieldDescriptor"] = []

    @property
    def fields(self) -> list["FieldDescriptor"]:
        return self._fields
    
    @fields.setter
    def fields(self, fields: list["FieldDescriptor"]) -> None:
        self._fields = fields
    
    @property
    def children(self) -> list[Descriptor]:
        return self.fields


class FieldDescriptor(Descriptor):
    def __init__(self, name: str, *, protogen_descriptor: Field, parent: "MessageDescriptor | OneofDescriptor"):
        super().__init__(name=name, protogen_descriptor=protogen_descriptor)
        self._parent: "MessageDescriptor | OneofDescriptor" = parent
        parent.fields.append(self)

    @property
    def children(self) -> list[Descriptor]:
        return []
    
    @property
    def python_name(self) -> str:
        name = self.name
        if json_name := self.protogen_descriptor.proto.json_name:
            name = json_name
        return name.lower().replace("-", "_")

    @property
    def description(self) -> str:
        return self.protogen_descriptor.location.leading_comments.strip()


class ServiceDescriptor(Descriptor):
    def __init__(self, name: str, *, protogen_descriptor: Service, parent: "FileDescriptor"):
        super().__init__(name=name, protogen_descriptor=protogen_descriptor)
        self._parent: "FileDescriptor" = parent
        parent.services.append(self)
        self._methods: list["MethodDescriptor"] = []

    @property
    def methods(self) -> list["MethodDescriptor"]:
        return self._methods
    
    @methods.setter
    def methods(self, methods: list["MethodDescriptor"]) -> None:
        self._methods = methods
    
    @property
    def children(self) -> list[Descriptor]:
        return self.methods


class MethodDescriptor(Descriptor):
    def __init__(self, name: str, *, protogen_descriptor: Method, parent: "ServiceDescriptor"):
        super().__init__(name=name, protogen_descriptor=protogen_descriptor)
        self._parent: "ServiceDescriptor" = parent
        parent.methods.append(self)

    @property
    def children(self) -> list[Descriptor]:
        return []


class VisitorInterface[T]:
    def visit(self, node: Descriptor, **kwargs) -> T:
        match node:
            case PackageDescriptor():
                return self.visit_package(node, **kwargs)
            case FileDescriptor():
                return self.visit_file(node, **kwargs)
            case MessageDescriptor():
                return self.visit_message(node, **kwargs)
            case EnumDescriptor():
                return self.visit_enum(node, **kwargs)
            case ServiceDescriptor():
                return self.visit_service(node, **kwargs)
            case OneofDescriptor():
                return self.visit_oneof(node, **kwargs)
            case MethodDescriptor():
                return self.visit_method(node, **kwargs)
            case EnumValueDescriptor():
                return self.visit_enum_value(node, **kwargs)
            case FieldDescriptor():
                return self.visit_field(node, **kwargs)
            case _:
                raise NotImplementedError(f"Visitor not implemented for {type(node)}")

    def visit_package(self, node: PackageDescriptor, **kwargs) -> T:
        raise NotImplementedError("Subclasses must implement this method")

    def visit_file(self, node: FileDescriptor, **kwargs) -> T:
        raise NotImplementedError("Subclasses must implement this method")

    def visit_message(self, node: MessageDescriptor, **kwargs) -> T:
        raise NotImplementedError("Subclasses must implement this method")

    def visit_enum(self, node: EnumDescriptor, **kwargs) -> T:
        raise NotImplementedError("Subclasses must implement this method")

    def visit_oneof(self, node: OneofDescriptor, **kwargs) -> T:
        raise NotImplementedError("Subclasses must implement this method")

    def visit_field(self, node: FieldDescriptor, **kwargs) -> T:
        raise NotImplementedError("Subclasses must implement this method")

    def visit_service(self, node: ServiceDescriptor, **kwargs) -> T:
        raise NotImplementedError("Subclasses must implement this method")

    def visit_method(self, node: MethodDescriptor, **kwargs) -> T:
        raise NotImplementedError("Subclasses must implement this method")

    def visit_enum_value(self, node: EnumValueDescriptor, **kwargs) -> T:
        raise NotImplementedError("Subclasses must implement this method")
