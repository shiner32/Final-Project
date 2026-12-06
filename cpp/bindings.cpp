// Exposes the C++ search to Python as the module final_project._search_cpp.
// Use it through src/final_project/search_cpp.py.
#define PY_SSIZE_T_CLEAN
#include <Python.h>

#include <cstring>
#include <new>
#include <stdexcept>
#include <string>

#include "search.hpp"

// search(algorithm, n, start_queens, legal_only, heuristic) -> list of (r, c) actions, or None
static PyObject* search(PyObject*, PyObject* args) {
    const char* algorithm;
    int n;
    PyObject* start_obj;
    int legal_only;
    const char* heuristic_name;
    if (!PyArg_ParseTuple(args, "siOps", &algorithm, &n, &start_obj, &legal_only, &heuristic_name))
        return nullptr;

    // start_queens: list of (r, c) tuples, like BoardState.queens
    std::vector<Queen> start_queens;
    PyObject* seq = PySequence_Fast(start_obj, "start_queens must be a list of (r, c) tuples");
    if (!seq) return nullptr;
    for (Py_ssize_t i = 0; i < PySequence_Fast_GET_SIZE(seq); ++i) {
        int r, c;
        if (!PyArg_ParseTuple(PySequence_Fast_GET_ITEM(seq, i), "ii", &r, &c)) {
            Py_DECREF(seq);
            return nullptr;
        }
        start_queens.push_back({r, c});
    }
    Py_DECREF(seq);

    Heuristic heuristic;
    if (std::strcmp(heuristic_name, "null") == 0) heuristic = nullHeuristic;
    else if (std::strcmp(heuristic_name, "attacked_queens") == 0) heuristic = attackedQueensHeuristic;
    else if (std::strcmp(heuristic_name, "attacked_squares") == 0) heuristic = attackedSquaresHeuristic;
    else return PyErr_Format(PyExc_ValueError, "unknown heuristic '%s'", heuristic_name);

    NodePtr result;
    try {
        BoardState start(n, start_queens);
        NQueensProblem problem(n, &start, legal_only != 0);
        if (std::strcmp(algorithm, "dfs") == 0) result = depthFirstSearch(problem);
        else if (std::strcmp(algorithm, "bfs") == 0) result = breadthFirstSearch(problem);
        else if (std::strcmp(algorithm, "gbfs") == 0) result = greedyBestFirstSearch(problem, heuristic);
        else return PyErr_Format(PyExc_ValueError, "unknown algorithm '%s'", algorithm);
    } catch (const std::bad_alloc&) {
        return PyErr_NoMemory();
    } catch (const std::invalid_argument& e) {
        PyErr_SetString(PyExc_ValueError, e.what());
        return nullptr;
    }

    if (!result) Py_RETURN_NONE;
    std::vector<Queen> path = getPath(result);
    PyObject* actions = PyList_New(static_cast<Py_ssize_t>(path.size()));
    if (!actions) return nullptr;
    for (size_t i = 0; i < path.size(); ++i) {
        PyList_SET_ITEM(actions, static_cast<Py_ssize_t>(i), Py_BuildValue("(ii)", path[i].first, path[i].second));
    }
    return actions;
}

static PyMethodDef methods[] = {
    {"search", search, METH_VARARGS, "search(algorithm, n, start_queens, legal_only, heuristic) -> actions or None"},
    {nullptr, nullptr, 0, nullptr},
};

static PyModuleDef module_def = {PyModuleDef_HEAD_INIT, "_search_cpp", nullptr, -1, methods,
                                 nullptr, nullptr, nullptr, nullptr};

PyMODINIT_FUNC PyInit__search_cpp(void) { return PyModule_Create(&module_def); }
