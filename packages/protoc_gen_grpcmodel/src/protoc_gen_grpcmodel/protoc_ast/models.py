"""An AST Representation of a Google Protobuf Descriptor.
Based on the analysis presented at 
https://github.com/lyft/protoc-gen-star?tab=readme-ov-file#hierarchy.
"""

from protogen import Method, EnumValue, Field, OneOf, Enum, Message, Service, File


ProtogenNode = Method | EnumValue | Field | OneOf | Enum | Message | Service | File


class Descriptor:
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
        return self.messages + self.enums + self.services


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
