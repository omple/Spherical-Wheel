// #Z - reading the joystick, bottons, sensors values (human interface device wrapper)

#include <Python.h>
#include "hidapi.h"

static hid_device *g_dev = NULL;

static PyObject *py_hid_version(PyObject *self, PyObject *args) {
    return PyUnicode_FromString(hid_version_str());
}

static PyObject *py_open(PyObject *self, PyObject *args) {
    int vendor_id, product_id;

    if (!PyArg_ParseTuple(args, "ii", &vendor_id, &product_id)) {
        return NULL;
    }

    if (g_dev != NULL) {
        hid_close(g_dev);
        g_dev = NULL;
    }

    g_dev = hid_open((unsigned short)vendor_id, (unsigned short)product_id, NULL);

    if (g_dev == NULL) {
        Py_RETURN_FALSE;
    }

    Py_RETURN_TRUE;
}

static PyObject *py_close(PyObject *self, PyObject *args) {
    if (g_dev != NULL) {
        hid_close(g_dev);
        g_dev = NULL;
    }
    Py_RETURN_NONE;
}

static PyObject *py_write(PyObject *self, PyObject *args) {
    const char *data;
    Py_ssize_t length;

    if (!PyArg_ParseTuple(args, "y#", &data, &length)) {
        return NULL;
    }

    if (g_dev == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "Device not open");
        return NULL;
    }

    int result = hid_write(g_dev, (const unsigned char *)data, (size_t)length);
    return PyLong_FromLong(result);
}

static PyObject *py_read(PyObject *self, PyObject *args) {
    int size = 64;

    if (!PyArg_ParseTuple(args, "|i", &size)) {
        return NULL;
    }

    if (g_dev == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "Device not open");
        return NULL;
    }

    unsigned char *buf = (unsigned char *)malloc(size);
    if (!buf) {
        return PyErr_NoMemory();
    }

    int result = hid_read(g_dev, buf, size);
    if (result < 0) {
        free(buf);
        PyErr_SetString(PyExc_RuntimeError, "hid_read failed");
        return NULL;
    }

    PyObject *ret = PyBytes_FromStringAndSize((const char *)buf, result);
    free(buf);
    return ret;
}

static PyMethodDef methods[] = {
    {"hid_version", py_hid_version, METH_NOARGS, "Return HIDAPI version"},
    {"open", py_open, METH_VARARGS, "Open HID device by VID/PID"},
    {"close", py_close, METH_NOARGS, "Close HID device"},
    {"write", py_write, METH_VARARGS, "Write bytes to HID device"},
    {"read", py_read, METH_VARARGS, "Read bytes from HID device"},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef module = {
    PyModuleDef_HEAD_INIT,
    "_hidwrap",
    NULL,
    -1,
    methods
};

PyMODINIT_FUNC PyInit__hidwrap(void) {
    return PyModule_Create(&module);
}