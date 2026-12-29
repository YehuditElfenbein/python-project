"""Tasks 2-5 (and parts of task 7) - analysis of the store sales."""
import os
import random
from datetime import date

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fileOperation import FileOperation
from helpers import handle_errors, show

DATE_FORMAT = "%d.%m.%Y"


class SalesData:
    """Holds the sales table and performs all the operations on it."""

    REQUIRED_COLUMNS = ["Customer ID", "Date", "Product",
                        "Price", "Quantity", "Total"]
    PRICE_BINS = [0, 100, 300, 700, np.inf]
    PRICE_LABELS = ["cheap", "medium", "expensive", "luxury"]

    def __init__(self, data):
        self.df = data
        self.convert_date_format()

    # ---------- property ----------
    @property
    def df(self):
        """The sales DataFrame."""
        return self._df

    @df.setter
    def df(self, data):
        """Accept only a DataFrame with all the required columns."""
        if not isinstance(data, pd.DataFrame):
            raise TypeError("sales data must be a DataFrame")
        missing = [name for name in self.REQUIRED_COLUMNS
                   if name not in data.columns]
        if missing:
            raise KeyError("missing columns {}".format(missing))
        self._df = data.copy()

    # ---------- Task 2 ----------
    @handle_errors
    def eliminate_duplicates(self):
        """Exercise 4 - remove duplicate rows and take care of null values.

        A missing Total is calculated. A row with another missing value
        cannot be analyzed, so it is removed.
        """
        others = [name for name in self.REQUIRED_COLUMNS if name != "Total"]
        clean = self.df.drop_duplicates().dropna(subset=others)
        clean = clean.fillna({"Total": clean["Price"] * clean["Quantity"]})
        self.df = clean.reset_index(drop=True)
        return self.df

    @handle_errors
    def calculate_total_sales(self):
        """Exercise 5 - total sales (money) of each product."""
        return self.group_with_function("Product", "Total", "sum")

    def _months(self):
        """Return the month of every row, for example 2023-01."""
        return self.df["Date"].dt.strftime("%Y-%m").rename("Month")

    def _calculate_quantity_per_product(self):
        """Return the number of units sold of each product."""
        return self.group_with_function("Product", "Quantity", "sum")

    def _calculate_total_sales_per_month(self):
        """Exercise 6 - total sales (money) of each month."""
        return self.df.groupby(self._months())["Total"].sum()

    def _identify_best_selling_product(self):
        """Exercise 7 - the product with the largest quantity sold."""
        return self._calculate_quantity_per_product().idxmax()

    def _identify_minimest_selling_product(self):
        """Return the product with the smallest quantity sold."""
        return self._calculate_quantity_per_product().idxmin()

    def _identify_month_with_highest_sales(self):
        """Exercise 8 - the month with the highest total sales."""
        return self._calculate_total_sales_per_month().idxmax()

    @handle_errors
    def analyze_sales_data(self):
        """Exercise 9 - return a dictionary with the main results."""
        return {
            "best_selling_product": self._identify_best_selling_product(),
            "month_with_highest_sales":
                self._identify_month_with_highest_sales(),
        }

    @handle_errors
    def extend_analysis(self, analysis):
        """Exercise 10 - add the minimest product and the monthly average."""
        average = self._calculate_total_sales_per_month().mean()
        analysis.update({
            "minimest_selling_product":
                self._identify_minimest_selling_product(),
            "average_month_sales": round(float(average), 2),
        })
        return analysis

    # ---------- Task 3 ----------
    @handle_errors
    def calculate_cumulative_sales(self):
        """Exercise 11 - cumulative sales of each product across months."""
        return self.df.pivot_table(index=self._months(), columns="Product",
                                   values="Total", aggfunc="sum",
                                   fill_value=0).cumsum()

    @handle_errors
    def add_90_percent_values_column(self):
        """Exercise 12 - add 'discount': 90% of the Quantity column.

        The sign % is not allowed in a Python name, so 'percent' is used.
        """
        self.df["discount"] = self.df["Quantity"] * 0.9
        return self.df

    @handle_errors
    def bar_chart_category_sum(self):
        """Exercise 13 - bar chart of the quantity sold of each product."""
        quantities = self._calculate_quantity_per_product()
        figure, axes = plt.subplots(figsize=(8, 5))
        bars = axes.bar(quantities.index, quantities.values,
                        width=0.6, color="#257de0")
        axes.bar_label(bars)
        axes.set(title="Quantity sold per product",
                 xlabel="Product", ylabel="Units")
        return figure

    @handle_errors
    def calculate_mean_quantity(self):
        """Exercise 14 - return mean, median and second max of Total."""
        totals = self.df["Total"].to_numpy()
        unique = np.unique(totals)
        second_max = unique[-2] if unique.size > 1 else np.nan
        return np.mean(totals), np.median(totals), second_max

    @handle_errors
    def filter_by_sellings_or(self):
        """Exercise 15.1 - sold more than 5 units, or not sold at all."""
        quantity = self.df["Quantity"]
        return self.df[np.logical_or(quantity > 5, quantity == 0)]

    @handle_errors
    def filter_by_sellings_and(self):
        """Exercise 15.2 - price above 300 and sold less than 2 times."""
        return self.df[np.logical_and(self.df["Price"] > 300,
                                      self.df["Quantity"] < 2)]

    @handle_errors
    def divide_by_2(self):
        """Exercise 16 - add the BLACK FRIDAY price, half of the price."""
        self.df["BlackFridayPrice"] = self.df["Price"] / 2
        return self.df

    @handle_errors
    def calculate_stats(self, columns: str = None):
        """Exercise 17 - max, sum, absolute values and cumulative max.

        :param columns: a column name, if None - all the numeric columns.
        """
        data = (self.df[[columns]] if columns
                else self.df.select_dtypes("number"))
        return {"max": data.max(), "sum": data.sum(),
                "absolute": data.abs(), "cumulative_max": data.cummax()}

    # ---------- Task 4 ----------
    @staticmethod
    def _fix_future_years(dates):
        """Replace a year from the future (a typo) by the common year."""
        years = dates.str[-4:]
        is_future = pd.to_numeric(years, errors="coerce") > date.today().year
        if is_future.any():
            common = years[~is_future].mode()[0]
            print("Fixed dates: {} -> year {}".format(
                dates[is_future].tolist(), common))
            dates = dates.where(~is_future, dates.str[:-4] + common)
        return dates

    @handle_errors
    def convert_date_format(self, date_columns: list = None):
        """Exercise 18 - convert columns to datetime, bad dates become NaT."""
        for column in date_columns or ["Date"]:
            values = self.df[column]
            if pd.api.types.is_datetime64_any_dtype(values):
                values = values.dt.strftime(DATE_FORMAT)
            self.df[column] = pd.to_datetime(self._fix_future_years(values),
                                             format=DATE_FORMAT,
                                             errors="coerce")
        return self.df

    @handle_errors
    def categorize_prices(self):
        """Exercise 19 - add a column with the category of the price."""
        self.df["PriceCategory"] = pd.cut(self.df["Price"], self.PRICE_BINS,
                                          labels=self.PRICE_LABELS)
        return self.df

    @handle_errors
    def change_index(self):
        """Exercise 20 - return the table indexed by CustomerId * Price."""
        new_index = self.df["Customer ID"] * self.df["Price"]
        return self.df.set_index(new_index.rename("CustomerId*Price"))

    @handle_errors
    def split_and_concat(self, axis=0):
        """Exercise 21 - cut the table to 2 and concatenate it back.

        :param axis: 0 - cut the rows, 1 - cut the columns.
        :return: first part, second part, concatenated table.
        """
        middle = self.df.shape[axis] // 2
        first, second = (
            (self.df.iloc[:, :middle], self.df.iloc[:, middle:]) if axis
            else (self.df.iloc[:middle], self.df.iloc[middle:]))
        return first, second, pd.concat([first, second], axis=axis)

    @handle_errors
    def complex_data_transformation(self):
        """Exercise 22 - return a new transposed DataFrame."""
        return self.df.T

    @handle_errors
    def group_with_function(self, column_do, column_use, func):
        """Exercise 23 - group by a column and run a function.

        :param column_do: the column to group by.
        :param column_use: the column that the function uses.
        :param func: function or its name, for example 'sum'.
        """
        return self.df.groupby(column_do)[column_use].agg(func)

    @handle_errors
    def locate_row(self, index):
        """Exercise 24.1 - one row by its index, in 2 ways."""
        position = self.df.index.get_loc(index)
        return self.df.loc[index], self.df.iloc[position]

    @handle_errors
    def locate_column(self, label):
        """Exercise 24.2 - one column by its label and by its position."""
        position = self.df.columns.get_loc(label)
        return self.df.loc[:, label], self.df.iloc[:, position]

    @handle_errors
    def locate_columns_and_rows_range(self, columns, start, stop):
        """Exercise 24.3 - specific columns, rows start to stop (included)."""
        return self.df.loc[start:stop, columns]

    @handle_errors
    def locate_rows_and_columns_range(self, rows, first, last):
        """Exercise 24.4 - specific rows, columns first to last (included)."""
        return self.df.loc[rows, first:last]

    def _filter_by_index(self, index_list):
        """Return the rows whose index is in the list."""
        return self.df[self.df.index.isin(index_list)]

    @handle_errors
    def filter_by_mask(self, mask_list, is_by_index=False):
        """Exercise 25 - filter the table by a mask.

        :param mask_list: a True/False value for every row, or a list of
            indexes when is_by_index is True.
        """
        return (self._filter_by_index(mask_list) if is_by_index
                else self.df[np.array(mask_list, dtype=bool)])

    # ---------- Task 5 ----------
    @handle_errors
    def find_wrong_totals(self):
        """Exercise 26 - rows where Total is not Price * Quantity."""
        expected = self.df["Price"] * self.df["Quantity"]
        wrong = self.df["Total"] != expected
        return self.df[wrong].assign(Expected=expected[wrong])

    @handle_errors
    def save_modified_sales_data(self, file_name="analyze_sales_data.xlsx"):
        """Exercise 27 - save the table and the results to an Excel file."""
        analysis = self.extend_analysis(self.analyze_sales_data())
        return FileOperation().save_to_excel({
            "Sales": self.df.assign(
                Date=self.df["Date"].dt.strftime(DATE_FORMAT)),
            "Analysis": pd.DataFrame(analysis.items(),
                                     columns=["Result", "Value"]),
            "Total per product": self.calculate_total_sales().reset_index(),
            "Total per month":
                self._calculate_total_sales_per_month().reset_index(),
            "Cumulative sales":
                self.calculate_cumulative_sales().reset_index(),
        }, file_name)

    @staticmethod
    @handle_errors
    def Save_Figures(path, figure):
        """Exercise 28 - save figures as PNG files in a folder.

        :param path: the folder, it is created if it does not exist.
        :param figure: one figure, or a dictionary of {name: figure}.
        :return: list of the saved files.
        """
        figures = figure if isinstance(figure, dict) else {"figure": figure}
        os.makedirs(path, exist_ok=True)
        saved = []
        for name, item in figures.items():
            saved.append(os.path.join(path, "{}.png".format(name)))
            item.savefig(saved[-1], bbox_inches="tight", dpi=120)
        return saved

    # ---------- Task 7 ----------
    @handle_errors
    def random_sale_number(self, product):
        """Task 7.3 - random number between units sold and highest payment.

        :return: list with the random number and the range it came from.
        """
        rows = self.df[self.df["Product"] == product]
        if rows.empty:
            raise ValueError("product {} does not exist".format(product))
        low, high = sorted((int(rows["Quantity"].sum()),
                            int(rows["Total"].max())))
        return [random.randint(low, high), range(low, high + 1)]

    def print_samples(self):
        """Task 7.6 - print the table, 3 first, 2 last and 1 random row."""
        show("Main table", self.df)
        show("3 first rows", self.df.head(3))
        show("2 last rows", self.df.tail(2))
        show("Random row", self.df.sample(1))

    def get_numeric_values(self):
        """Task 7.7 - go over all the numeric values with one loop only."""
        values = []
        for value in self.df.select_dtypes("number").to_numpy().flat:
            values.append(float(value))
        return values
