// Thin CPython binding for nqueens_search.hpp, exposed as final_project._search_cpp.
// The user-facing API lives in src/final_project/search_cpp.py; this module only
// converts arguments and results. Written against the plain C API so building it
// needs nothing but a C++17 compiler (no pybind11 / CMake).
#define PY_SSIZE_T_CLEAN
#include <Python.h>

#include <cstring>
#include <new>
#include <stdexcept>
#include <string>
#include <vector>

#include "nqueens_search.hpp"

namespace {

bool parse_algorithm(const char* name, nqueens::Algorithm* out) {
    if (std::strcmp(name, "dfs") == 0) { *out = nqueens::Algorithm::DFS; return true; }
    if (std::strcmp(name, "bfs") == 0) { *out = nqueens::Algorithm::BFS; return true; }
    if (std::strcmp(name, "gbfs") == 0) { *out = nqueens::Algorithm::GBFS; return true; }
    PyErr_Format(PyExc_ValueError, "unknown algorithm '%s' (expected dfs, bfs or gbfs)", name);
    return false;
}

bool parse_heuristic(const char* name, nqueens::Heuristic* out) {
    if (std::strcmp(name, "null") == 0) { *out = nqueens::Heuristic::Null; return true; }
    if (std::strcmp(name, "attacked_queens") == 0) { *out = nqueens::Heuristic::AttackedQueens; return true; }
    if (std::strcmp(name, "attacked_squares") == 0) { *out = nqueens::Heuristic::AttackedSquares; return true; }
    PyErr_Format(PyExc_ValueError,
                 "unknown heuristic '%s' (expected null, attacked_queens or attacked_squares)", name);
    return false;
}

bool parse_rows(PyObject* obj, std::vector<int>* out) {
    PyObject* seq = PySequence_Fast(obj, "start_rows must be a sequence of ints");
    if (!seq) return false;
    const Py_ssize_t len = PySequence_Fast_GET_SIZE(seq);
    out->reserve(static_cast<std::size_t>(len));
    for (Py_ssize_t i = 0; i < len; ++i) {
        const long v = PyLong_AsLong(PySequence_Fast_GET_ITEM(seq, i));
        if (v == -1 && PyErr_Occurred()) { Py_DECREF(seq); return false; }
        out->push_back(static_cast<int>(v));
    }
    Py_DECREF(seq);
    return true;
}

// search(algorithm, n, start_rows, legal_only, heuristic="attacked_squares")
//   -> (found, rows, nodes_expanded, nodes_generated, nodes_pruned, max_frontier)
PyObject* py_search(PyObject*, PyObject* args, PyObject* kwargs) {
    static const char* keywords[] = {"algorithm", "n", "start_rows", "legal_only", "heuristic", nullptr};
    const char* algorithm_name = nullptr;
    int n = 0;
    PyObject* start_obj = nullptr;
    int legal_only = 0;
    const char* heuristic_name = "attacked_squares";
    if (!PyArg_ParseTupleAndKeywords(args, kwargs, "siOp|s", const_cast<char**>(keywords),
                                     &algorithm_name, &n, &start_obj, &legal_only, &heuristic_name))
        return nullptr;

    nqueens::Algorithm algorithm;
    nqueens::Heuristic heuristic;
    std::vector<int> start_rows;
    if (!parse_algorithm(algorithm_name, &algorithm) || !parse_heuristic(heuristic_name, &heuristic) ||
        !parse_rows(start_obj, &start_rows))
        return nullptr;

    // Run without the GIL. Every few thousand expansions, briefly take it back
    // to let Python process signals, so Ctrl-C interrupts a long search.
    PyThreadState* thread_state = PyEval_SaveThread();
    const nqueens::CancelFn cancel = [&thread_state]() {
        PyEval_RestoreThread(thread_state);
        const bool interrupted = PyErr_CheckSignals() != 0;
        thread_state = PyEval_SaveThread();
        return interrupted;
    };

    nqueens::SearchResult result;
    PyObject* error_type = nullptr;
    std::string error_message;
    try {
        result = nqueens::search(n, start_rows, legal_only != 0, algorithm, heuristic, cancel);
    } catch (const std::bad_alloc&) {
        error_type = PyExc_MemoryError;
        error_message = "out of memory during search";
    } catch (const std::invalid_argument& e) {
        error_type = PyExc_ValueError;
        error_message = e.what();
    } catch (const std::exception& e) {
        error_type = PyExc_RuntimeError;
        error_message = e.what();
    }
    PyEval_RestoreThread(thread_state);

    if (error_type) {
        PyErr_SetString(error_type, error_message.c_str());
        return nullptr;
    }
    if (result.cancelled) return nullptr;  // PyErr_CheckSignals already set the exception

    PyObject* rows = PyList_New(static_cast<Py_ssize_t>(result.rows.size()));
    if (!rows) return nullptr;
    for (std::size_t i = 0; i < result.rows.size(); ++i) {
        PyObject* v = PyLong_FromLong(result.rows[i]);
        if (!v) { Py_DECREF(rows); return nullptr; }
        PyList_SET_ITEM(rows, static_cast<Py_ssize_t>(i), v);
    }
    return Py_BuildValue("(ONKKKK)", result.found ? Py_True : Py_False, rows,
                         static_cast<unsigned long long>(result.expanded),
                         static_cast<unsigned long long>(result.generated),
                         static_cast<unsigned long long>(result.pruned),
                         static_cast<unsigned long long>(result.max_frontier));
}

PyMethodDef methods[] = {
    {"search", reinterpret_cast<PyCFunction>(reinterpret_cast<void (*)(void)>(py_search)),
     METH_VARARGS | METH_KEYWORDS,
     "search(algorithm, n, start_rows, legal_only, heuristic='attacked_squares')\n"
     "-> (found, rows, nodes_expanded, nodes_generated, nodes_pruned, max_frontier)\n\n"
     "Low-level entry point. Use final_project.search_cpp instead."},
    {nullptr, nullptr, 0, nullptr},
};

PyModuleDef module_def = {
    PyModuleDef_HEAD_INIT, "_search_cpp",
    "C++ implementations of the n-Queens search algorithms (low-level binding).",
    -1, methods, nullptr, nullptr, nullptr, nullptr,
};

}  // namespace

PyMODINIT_FUNC PyInit__search_cpp(void) { return PyModule_Create(&module_def); }
