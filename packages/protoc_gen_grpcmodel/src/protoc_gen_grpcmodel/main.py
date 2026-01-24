'''grpcmodel plugin for protogen protoc.'''

import protogen
from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel import protoc_gen_grpcmodel
from protoc_gen_grpcmodel.scripts.protoc_gen_grpcmodel.utils import grpcmodel_import


def main():
    opts = protogen.Options(py_import_func=grpcmodel_import)
    opts.run(protoc_gen_grpcmodel)

if __name__ == "__main__":
    main()