"""Build configuration for the C++ extension final_project._search_cpp.

Everything else about the package is declared in pyproject.toml; setuptools
reads this file only for the extension module. You normally don't run it
directly: `uv sync` builds the extension.
"""
import sys

from setuptools import Extension, setup

if sys.platform == "win32":
    compile_args = ["/std:c++17", "/O2"]
else:
    compile_args = ["-std=c++17", "-O3"]

setup(
    ext_modules=[
        Extension(
            name="final_project._search_cpp",
            sources=["cpp/nqueens_search.cpp", "cpp/bindings.cpp"],
            include_dirs=["cpp"],
            depends=["cpp/nqueens_search.hpp"],
            language="c++",
            extra_compile_args=compile_args,
        )
    ],
)
