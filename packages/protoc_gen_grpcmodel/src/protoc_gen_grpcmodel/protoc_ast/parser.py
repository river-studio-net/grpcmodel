from typing import Any
from protoc_gen_grpcmodel.protoc_ast.models import *
import protogen


def import_method_to_ast(input_node: protogen.Method, parent: Descriptor) -> MethodDescriptor:
    return MethodDescriptor(name=input_node.proto.name, protogen_descriptor=input_node, parent=parent)


def import_enum_value_to_ast(input_node: protogen.EnumValue, parent: Descriptor) -> EnumValueDescriptor:
    return EnumValueDescriptor(name=input_node.proto.name, protogen_descriptor=input_node, parent=parent)


def import_field_to_ast(input_node: protogen.Field, parent: Descriptor) -> FieldDescriptor:
    return FieldDescriptor(name=input_node.proto.name, protogen_descriptor=input_node, parent=parent)


def import_one_of_to_ast(input_node: protogen.OneOf, parent: Descriptor) -> OneofDescriptor:
    node = OneofDescriptor(name=input_node.proto.name, protogen_descriptor=input_node, parent=parent)
    for field in input_node.fields:
        import_field_to_ast(field, parent=node)
    return node
    

def import_enum_to_ast(input_node: protogen.Enum, parent: Descriptor) -> EnumDescriptor:
    node = EnumDescriptor(name=input_node.proto.name, protogen_descriptor=input_node, parent=parent)
    for value in input_node.values:
        import_enum_value_to_ast(value, parent=node)
    return node


def import_message_to_ast(input_node: protogen.Message, parent: Descriptor) -> MessageDescriptor:
    node = MessageDescriptor(name=input_node.proto.name, protogen_descriptor=input_node, parent=parent)
    for field in input_node.fields:
        import_field_to_ast(field, parent=node)
    for one_of in input_node.oneofs:
        import_one_of_to_ast(one_of, parent=node)
    for message in input_node.messages:
        import_message_to_ast(message, parent=node)
    for enum in input_node.enums:
        import_enum_to_ast(enum, parent=node)
    return node


def import_service_to_ast(input_node: protogen.Service, parent: Descriptor) -> ServiceDescriptor:
    node = ServiceDescriptor(name=input_node.proto.name, protogen_descriptor=input_node, parent=parent)
    for method in input_node.methods:
        import_method_to_ast(method, parent=node)
    return node


def import_file_to_ast(input_node: protogen.File, parent: Descriptor) -> FileDescriptor:
    node = FileDescriptor(name=input_node.proto.name, protogen_descriptor=input_node, parent=parent)
    for enum in input_node.enums:
        import_enum_to_ast(enum, parent=node)
    for message in input_node.messages:
        import_message_to_ast(message, parent=node)
    for service in input_node.services:
        import_service_to_ast(service, parent=node)
    return node


def import_protobuf_to_ast(input_node: Any, parent: Descriptor = None) -> Descriptor:
    match input_node:
        # leaf nodes
        case protogen.Method():
            return import_method_to_ast(input_node, parent=parent)
        case protogen.EnumValue():
            return import_enum_value_to_ast(input_node, parent=parent)
        case protogen.Field():
            return import_field_to_ast(input_node, parent=parent)
        
        # non-leaf nodes
        case protogen.OneOf():
            return import_one_of_to_ast(input_node, parent=parent)
        case protogen.Enum():
            return import_enum_to_ast(input_node, parent=parent)
        case protogen.Message():
            return import_message_to_ast(input_node, parent=parent)
        case protogen.Service():
            return import_service_to_ast(input_node, parent=parent)
        case protogen.File():
            return import_file_to_ast(input_node, parent=parent)
        case _:
            raise ValueError(f"Unsupported node type: {type(input_node)}")
