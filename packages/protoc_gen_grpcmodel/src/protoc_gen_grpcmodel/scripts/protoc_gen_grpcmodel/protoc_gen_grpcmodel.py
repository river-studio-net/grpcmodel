import sys
import protogen
from protoc_gen_grpcmodel.protoc_ast import PackageDescriptor as ProtobufPackageDescriptor, import_protobuf_to_ast
from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel.grpcmodel_visitor import GRPCModelProtogenVisitor


def protoc_gen_grpcmodel(plugin: protogen.Plugin):
    options = plugin.parameter
    sys.stderr.write(f"options: {options}\n")
    packages: dict[str, ProtobufPackageDescriptor] = {}
    for f in plugin.files_to_generate:
        if (package := f.proto.package) not in packages:
            packages[package] = ProtobufPackageDescriptor(name=package, protogen_descriptor=f)
        import_protobuf_to_ast(f, parent=packages[package])

    visitor = GRPCModelProtogenVisitor(plugin=plugin)
    for package in packages.values():
        sys.stderr.write(f"package: {package.to_string()}\n")
        package.visit(visitor)
    return plugin
