"""Root pytest conftest.

Its only job is to exist: pytest inserts the directory of a top-level
conftest.py at the front of sys.path when collecting it, which is what lets
tests (and the `except ImportError: from plugins...` fallback used inside the
plugins themselves) resolve `plugins.module_utils.*` as a namespace package
without the collection being installed under ansible_collections/.
"""
