from importlib import import_module, util
from pathlib import Path
import sys


def _load_native_hidwrap():
    try:
        return import_module("_hidwrap")
    except ImportError:
        pass

    package_dir = Path(__file__).resolve().parent
    search_roots = [
        package_dir,
        package_dir.parent.parent / "build" / "lib.win-amd64-cpython-314" / "mypkg",
        package_dir.parent.parent / "build" / "lib.win-amd64-cpython-313" / "mypkg",
    ]

    for root in search_roots:
        for candidate in root.glob("_hidwrap*.pyd"):
            spec = util.spec_from_file_location("_hidwrap", candidate)
            if spec is None or spec.loader is None:
                continue

            module = util.module_from_spec(spec)
            sys.modules.setdefault("_hidwrap", module)
            spec.loader.exec_module(module)
            return module

    raise ImportError("Could not locate the native _hidwrap extension")


_native = _load_native_hidwrap()

hid_version = _native.hid_version
open = _native.open
close = _native.close
read = _native.read
write = _native.write
