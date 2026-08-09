from setuptools import Extension, find_namespace_packages, setup

ext_modules = [
    Extension(
        "mypkg._hidwrap",
        sources=[
            "src/mypkg/_hidwrap.c",
            "vendor/hidapi/windows/hid.c",
        ],
        include_dirs=[
            "vendor/hidapi/hidapi",
        ],
        libraries=[
            "setupapi",
        ],
    )
]

setup(
    package_dir={"": "src"},
    packages=find_namespace_packages(where="src", include=["mypkg*"]),
    ext_modules=ext_modules,
)