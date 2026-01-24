import subprocess
from pathlib import Path

REPO = Path("/home/shir/git/grpcmodel")
PROTO_ROOT = REPO / "packages/protoc_gen_grpcmodel/test/data/proto"
DEBUG_ROOT = REPO / "packages/protoc_gen_grpcmodel/test/data/debug"
WELL_KNOWN_TYPES = REPO / ".venv/lib/python3.13/site-packages/grpc_tools/_proto"  # adjust if needed
DEBUG_ROOT.mkdir(parents=True, exist_ok=True)

def main():
    for entry in sorted(PROTO_ROOT.iterdir()):
        if entry.is_file() and entry.suffix == ".proto":
            # standalone file
            out_file = DEBUG_ROOT / entry.name.replace(".proto", "")
            out_file.parent.mkdir(parents=True, exist_ok=True)
            cmd = [
                "protoc",
                f"-I{entry.parent}",
                f"-I{WELL_KNOWN_TYPES}",
                f"--debug_out={out_file}:{out_file}",
                str(entry),
            ]
            print("Running:", " ".join(cmd))
            subprocess.run(cmd, check=True)

        elif entry.is_dir():
            # folder compiled as one unit
            protos = sorted(p for p in entry.rglob("*.proto"))
            if not protos:
                continue
            out_file = DEBUG_ROOT / entry.name
            out_file.parent.mkdir(parents=True, exist_ok=True)
            cmd = [
                "protoc",
                f"-I{entry}",
                f"-I{WELL_KNOWN_TYPES}",
                f"--debug_out={out_file}:{out_file}",
                *map(str, protos),
            ]
            print("Running:", " ".join(cmd))
            subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
