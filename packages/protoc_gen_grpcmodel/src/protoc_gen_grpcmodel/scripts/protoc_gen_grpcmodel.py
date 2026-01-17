import protogen
from protoc_gen_grpcmodel.protoc_ast import PackageDescriptor, import_protobuf_to_ast


def protoc_gen_grpcmodel(gen: protogen.Plugin):
    packages: set[PackageDescriptor] = set()
    for f in gen.files_to_generate:
        package = PackageDescriptor(name=f.proto.package, protogen_descriptor=f)
        packages.add(package)
        import_protobuf_to_ast(f, parent=package)
    
    for package in packages:
        print(package.to_string())
