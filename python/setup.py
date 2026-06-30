from setuptools import setup, Extension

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
    packages=["mypkg", "mypkg.UI", "mypkg.UI.windows"],
    ext_modules=ext_modules,
)