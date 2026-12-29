"""Shared helpers: error decorator, printing and general functions (task 7)."""
import sys
from datetime import datetime
from functools import wraps

AUTHOR = "Yehudit"

# Task 7.1 - the common errors that are handled in the project.
ERROR_TITLES = {
    FileNotFoundError: "missing file error",
    PermissionError: "access error",
    KeyError: "missing column or key error",
    IndexError: "index error",
    ValueError: "value error",
    TypeError: "type error",
    ImportError: "missing library error",
}


def format_error(error):
    """Return the error text between two stamps: name, date and time."""
    title = next(text for kind, text in ERROR_TITLES.items()
                 if isinstance(error, kind))
    now = datetime.now().strftime("%d.%m.%y, %H:%M")
    return "<{0}, {1}> {2}: {3} <{0}>".format(AUTHOR, now, title, error)


def handle_errors(func):
    """Decorator: print a stamped message on a common error, return None."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except tuple(ERROR_TITLES) as error:
            print(format_error(error))
            return None
    return wrapper


def show(title, value=""):
    """Print every result of the project in one uniform format."""
    print("\n--- {} ---\n{}".format(title, value))


def print_python_version():
    """Task 7.4 - print the version of the running Python."""
    show("Python version", sys.version)


def split_arguments(*args, **kwargs):
    """Task 7.5 - print the numeric untagged values, return the tagged ones.

    :return: dictionary of the name=value arguments.
    """
    for value in args:
        if isinstance(value, (int, float)):
            print("numeric value: {}".format(value))
    return kwargs
