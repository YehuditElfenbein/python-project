"""Main of the FileOperation class."""
import os

from fileOperation import FileOperation
from helpers import handle_errors, show

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


@handle_errors
def create_word_example(file_path):
    """Create a small Word file, so there is a file to read."""
    from docx import Document
    document = Document()
    document.add_paragraph("Yafe Nof - Judaica store")
    document.add_paragraph("Sales report 2023")
    document.save(file_path)


def main():
    """Run all the methods of FileOperation."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    files = FileOperation()

    excel_data = files.read_excel(os.path.join(BASE_DIR, "YafeNof2.xlsx"))
    show("Excel file", excel_data)

    csv_data = files.read_csv(os.path.join(BASE_DIR, "YafeNof.csv"), ["Date"])
    show("CSV file, dates converted while reading", csv_data)

    word_path = os.path.join(OUTPUT_DIR, "example.docx")
    create_word_example(word_path)
    show("Word file", files.read_word(word_path))

    show("Saved file", files.save_to_excel(
        excel_data, os.path.join(OUTPUT_DIR, "copy.xlsx")))

    show("Error example - a file that does not exist")
    files.read_excel("no_such_file.xlsx")


if __name__ == "__main__":
    main()
