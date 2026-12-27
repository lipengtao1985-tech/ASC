"""Collect module-level test functions under unittest discovery.

CI runs `python -m unittest discover -s tests`, which only collects
unittest.TestCase classes. Several test modules are written as plain
functions, some using a tmp_path argument. This helper turns those
functions into TestCase instances without requiring pytest.
"""
import inspect
import re
import tempfile
import unittest
from pathlib import Path


class Raises:
    """Minimal stand-in for pytest.raises, including .value and match=."""

    def __init__(self, expected, match=None):
        self.expected = expected
        self.match = match
        self.value = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            raise AssertionError(f"{self.expected.__name__} was not raised")
        if not issubclass(exc_type, self.expected):
            return False
        if self.match is not None and re.search(self.match, str(exc)) is None:
            raise AssertionError(f"{exc!r} does not match {self.match!r}")
        self.value = exc
        return True


class FunctionCase(unittest.TestCase):
    def __init__(self, fn):
        super().__init__("runTest")
        self.fn = fn

    def id(self):
        return f"{self.fn.__module__}.{self.fn.__name__}"

    def __str__(self):
        return f"{self.fn.__name__} ({self.fn.__module__})"

    def runTest(self):
        params = inspect.signature(self.fn).parameters
        if not params:
            self.fn()
            return
        if list(params) == ["tmp_path"]:
            with tempfile.TemporaryDirectory() as directory:
                self.fn(Path(directory))
            return
        raise AssertionError(
            "unsupported test parameters: " + ", ".join(params)
        )


def function_suite(module):
    suite = unittest.TestSuite()
    for name, fn in inspect.getmembers(module, inspect.isfunction):
        if name.startswith("test_") and fn.__module__ == module.__name__:
            suite.addTest(FunctionCase(fn))
    return suite
