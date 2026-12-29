"""Unit tests of the FileOperation class."""
import os
import tempfile
import unittest

import pandas as pd

from fileOperation import FileOperation, FileReader


class FileOperationTest(unittest.TestCase):
    """Tests reading, saving and error handling."""

    def setUp(self):
        self.files = FileOperation()
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.data = pd.DataFrame({"Product": ["Sidur", "Gmara"],
                                  "Price": [50, 300]})

    def path(self, name):
        """Return a path inside the temporary folder."""
        return os.path.join(self.folder.name, name)

    def test_save_and_read_excel(self):
        path = self.files.save_to_excel(self.data, self.path("a.xlsx"))
        pd.testing.assert_frame_equal(self.files.read_excel(path), self.data)

    def test_save_overwrites_existing_file(self):
        path = self.path("a.xlsx")
        self.files.save_to_excel(self.data, path)
        self.files.save_to_excel(self.data.head(1), path)
        self.assertEqual(len(self.files.read_excel(path)), 1)

    def test_save_several_sheets(self):
        path = self.path("a.xlsx")
        self.files.save_to_excel({"A": self.data, "B": self.data}, path)
        with pd.ExcelFile(path) as file:
            self.assertEqual(file.sheet_names, ["A", "B"])

    def test_read_csv(self):
        self.data.to_csv(self.path("a.csv"), index=False)
        result = self.files.read_csv(self.path("a.csv"))
        pd.testing.assert_frame_equal(result, self.data)

    def test_read_csv_converts_dates(self):
        pd.DataFrame({"Date": ["15.01.2023"]}).to_csv(self.path("d.csv"),
                                                      index=False)
        result = self.files.read_csv(self.path("d.csv"), ["Date"])
        self.assertEqual(result["Date"][0], pd.Timestamp(2023, 1, 15))

    def test_missing_files_return_none(self):
        self.assertIsNone(self.files.read_excel(self.path("none.xlsx")))
        self.assertIsNone(self.files.read_csv(self.path("none.csv")))

    def test_interface_must_be_implemented(self):
        with self.assertRaises(NotImplementedError):
            FileReader().read("file")


if __name__ == "__main__":
    unittest.main()
