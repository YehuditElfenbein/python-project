"""Task 1 - reading and saving files (and task 7.2 - more file types)."""
import os

import pandas as pd

from helpers import handle_errors


class FileReader:
    """A basic interface: every file reader must implement read()."""

    def read(self, file_path):
        """Return the content of the file."""
        raise NotImplementedError("read() must be implemented")


class ExcelReader(FileReader):
    """Reads Excel files."""

    def read(self, file_path):
        """Return the first sheet as a DataFrame."""
        return pd.read_excel(file_path)


class CsvReader(FileReader):
    """Reads CSV files."""

    def __init__(self, date_columns=None):
        self._date_columns = date_columns

    def read(self, file_path):
        """Return a DataFrame, date columns are converted while reading."""
        options = {"parse_dates": self._date_columns,
                   "date_format": "%d.%m.%Y"} if self._date_columns else {}
        return pd.read_csv(file_path, **options)


class WordReader(FileReader):
    """Reads Word files (text only, without tables)."""

    def read(self, file_path):
        """Return a list with the text of every paragraph."""
        # Imported here so only Word files require the python-docx library.
        from docx import Document
        # Opened by Python, so a missing file raises FileNotFoundError.
        with open(file_path, "rb") as file:
            return [line.text for line in Document(file).paragraphs]


class FileOperation:
    """Reads files of several types and saves data to Excel."""

    @staticmethod
    def _read(reader, file_path):
        """Read the file with any object that implements FileReader."""
        return reader.read(file_path)

    @handle_errors
    def read_excel(self, file_path: str):
        """Exercise 1 - read an Excel file into a DataFrame."""
        return self._read(ExcelReader(), file_path)

    @handle_errors
    def read_csv(self, file_path: str, date_columns=None):
        """Exercise 1 - read a CSV file into a DataFrame."""
        return self._read(CsvReader(date_columns), file_path)

    @handle_errors
    def read_word(self, file_path: str):
        """Task 7.2 - read the paragraphs of a Word file."""
        return self._read(WordReader(), file_path)

    @handle_errors
    def save_to_excel(self, data, file_name: str):
        """Exercise 2 - save data to an Excel file, overwrite if it exists.

        :param data: a DataFrame, or a dictionary of {sheet name: DataFrame}.
        :return: the name of the saved file.
        """
        sheets = data if isinstance(data, dict) else {"Sheet1": data}
        os.makedirs(os.path.dirname(file_name) or ".", exist_ok=True)
        with pd.ExcelWriter(file_name) as writer:
            for sheet_name, table in sheets.items():
                pd.DataFrame(table).to_excel(writer, sheet_name=sheet_name,
                                             index=False)
        return file_name
