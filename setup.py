"""Compiles the C++ search (cpp/) into the module final_project._search_cpp.
You don't run this directly: `uv sync` does it."""
import sys

from setuptools import Extension, setup

compile_args = ["/std:c++17", "/O2"] if sys.platform == "win32" else ["-std=c++17", "-O3"]

setup(
    ext_modules=[
        Extension(
            name="final_project._search_cpp",
            sources=["cpp/bindings.cpp"],
            depends=["cpp/problem.hpp", "cpp/search.hpp", "cpp/util.hpp"],
            language="c++",
            extra_compile_args=compile_args,
        )
    ],
)
