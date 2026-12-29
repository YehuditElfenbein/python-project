"""Main of the SalesData class - tasks 2-7."""
import os

import matplotlib.pyplot as plt
import pandas as pd

from fileOperation import FileOperation
from helpers import (handle_errors, print_python_version, show,
                     split_arguments)
from salesCharts import create_all_charts
from salesData import SalesData

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


def run_task_2(sales):
    """Cleaning and basic analysis."""
    show("4. Without duplicates and nulls", sales.eliminate_duplicates())
    show("5. Total sales per product", sales.calculate_total_sales())
    analysis = sales.analyze_sales_data()
    show("9. Analysis", analysis)
    show("10. Extended analysis", sales.extend_analysis(analysis))


def run_task_3(sales):
    """Data manipulation."""
    show("11. Cumulative sales", sales.calculate_cumulative_sales())
    show("12. Discount column", sales.add_90_percent_values_column())
    mean, median, second_max = sales.calculate_mean_quantity()
    show("14. Total column", "mean: {:.2f}, median: {}, second max: {}".format(
        mean, median, second_max))
    show("15. More than 5 or 0 units", sales.filter_by_sellings_or())
    show("15. Price above 300 and less than 2 units",
         sales.filter_by_sellings_and())
    show("16. Black Friday price", sales.divide_by_2())
    for column in (None, "Price"):
        for name, result in sales.calculate_stats(column).items():
            show("17. {} of {}".format(name, column or "all columns"), result)


def run_task_4(sales):
    """Data handling."""
    show("18. Column types after the date conversion", sales.df.dtypes)
    show("19. Price categories", sales.categorize_prices())
    show("20. New index", sales.change_index())
    first, second, united = sales.split_and_concat()
    show("21. Split and concat", "{} + {} -> {}".format(
        first.shape, second.shape, united.shape))
    show("22. Transposed", sales.complex_data_transformation())
    show("23. Average price per product",
         sales.group_with_function("Product", "Price", "mean"))
    by_loc, by_iloc = sales.locate_row(3)
    show("24. Row by loc", by_loc)
    show("24. Row by iloc", by_iloc)
    by_label, by_position = sales.locate_column("Product")
    show("24. Column by label", by_label)
    show("24. Column by position", by_position)
    show("24. 3 columns, range of rows", sales.locate_columns_and_rows_range(
        ["Product", "Price", "Total"], 2, 6))
    show("24. 3 rows, range of columns", sales.locate_rows_and_columns_range(
        [1, 5, 9], "Date", "Price"))
    show("25. Filter by mask", sales.filter_by_mask(sales.df["Price"] > 1000))
    show("25. Filter by indexes", sales.filter_by_mask([0, 2, 4], True))


def run_tasks_5_and_6(sales):
    """Errors, charts and saving."""
    show("26. Rows with a wrong Total", sales.find_wrong_totals())
    show("26. Error examples")
    sales.calculate_stats("NoSuchColumn")
    sales.calculate_stats("Product")
    sales.locate_row(1000)
    FileOperation().read_csv("no_such_file.csv")

    show("27. Saved file", sales.save_modified_sales_data(
        os.path.join(OUTPUT_DIR, "analyze_sales_data.xlsx")))
    saved = SalesData.Save_Figures(os.path.join(OUTPUT_DIR, "figures"),
                                   create_all_charts(sales))
    show("28. Saved figures", "\n".join(saved))


def run_task_7(sales):
    """General functions."""
    number, numbers_range = sales.random_sale_number("Sidur")
    show("7.3 Random number", "{} from {}".format(number, numbers_range))
    print_python_version()
    show("7.5 Untagged and tagged arguments")
    print(split_arguments(5, "text", 7.5, store="Yafe Nof", year=2023))
    values = sales.get_numeric_values()
    show("7.7 Numeric values", "{} values, the first: {}".format(
        len(values), values[:10]))


@handle_errors
def main():
    """Run all the tasks on the sales file."""
    pd.set_option("display.max_columns", None, "display.width", 200)
    data = FileOperation().read_csv(os.path.join(BASE_DIR, "YafeNof.csv"))
    sales = SalesData(data)
    # Task 7.6 - the table is printed 3 times during the run.
    sales.print_samples()
    run_task_2(sales)
    sales.print_samples()
    run_task_3(sales)
    run_task_4(sales)
    sales.print_samples()
    run_tasks_5_and_6(sales)
    run_task_7(sales)
    plt.show()


if __name__ == "__main__":
    main()
