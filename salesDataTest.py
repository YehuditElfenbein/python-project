"""Unit tests of the SalesData class."""
import os
import tempfile
import unittest

import matplotlib
import numpy as np
import pandas as pd

from salesData import SalesData

matplotlib.use("Agg")


class SalesDataTest(unittest.TestCase):
    """Tests the methods on a small table with known results."""

    def setUp(self):
        self.data = pd.DataFrame({
            "Customer ID": [1, 2, 3, 4],
            "Date": ["01.01.2023", "02.01.2023", "03.02.2023", "04.02.2320"],
            "Product": ["Sidur", "Gmara", "Sidur", "Gmara"],
            "Price": [50, 400, 60, 500],
            "Quantity": [10, 1, 0, 3],
            "Total": [500, 400, 0, 1500]})
        self.sales = SalesData(self.data)

    def test_property_rejects_bad_data(self):
        with self.assertRaises(TypeError):
            SalesData([1, 2])
        with self.assertRaises(KeyError):
            SalesData(self.data.drop(columns="Price"))

    def test_future_year_is_fixed(self):
        self.assertEqual(self.sales.df["Date"][3], pd.Timestamp(2023, 2, 4))

    def test_future_year_is_fixed_after_reading_as_date(self):
        self.data["Date"] = [pd.Timestamp(2023, 1, 1)] * 3 + [
            pd.Timestamp(2200, 2, 4)]
        self.assertEqual(SalesData(self.data).df["Date"][3],
                         pd.Timestamp(2023, 2, 4))

    def test_eliminate_duplicates_and_nulls(self):
        extra = self.data.iloc[[0, 1, 1]].copy()
        extra["Customer ID"] = [1, 7, 8]
        extra["Total"] = [500, np.nan, 400]
        extra["Product"] = ["Sidur", "Gmara", None]
        sales = SalesData(pd.concat([self.data, extra]))
        result = sales.eliminate_duplicates()
        self.assertEqual(result["Customer ID"].tolist(), [1, 2, 3, 4, 7])
        self.assertEqual(result["Total"].iloc[-1], 400)

    def test_calculate_total_sales(self):
        self.assertEqual(self.sales.calculate_total_sales().to_dict(),
                         {"Gmara": 1900, "Sidur": 500})

    def test_analysis(self):
        analysis = self.sales.extend_analysis(self.sales.analyze_sales_data())
        self.assertEqual(analysis, {
            "best_selling_product": "Sidur",
            "month_with_highest_sales": "2023-02",
            "minimest_selling_product": "Gmara",
            "average_month_sales": 1200.0})

    def test_cumulative_sales(self):
        result = self.sales.calculate_cumulative_sales()
        self.assertEqual(result["Gmara"].tolist(), [400, 1900])

    def test_new_columns(self):
        self.sales.add_90_percent_values_column()
        self.sales.divide_by_2()
        self.sales.categorize_prices()
        self.assertEqual(self.sales.df["discount"][0], 9)
        self.assertEqual(self.sales.df["BlackFridayPrice"][1], 200)
        self.assertEqual(self.sales.df["PriceCategory"].tolist(),
                         ["cheap", "expensive", "cheap", "expensive"])

    def test_mean_median_second_max(self):
        mean, median, second_max = self.sales.calculate_mean_quantity()
        self.assertEqual((mean, median, second_max), (600, 450, 500))

    def test_filters(self):
        self.assertEqual(self.sales.filter_by_sellings_or().index.tolist(),
                         [0, 2])
        self.assertEqual(self.sales.filter_by_sellings_and().index.tolist(),
                         [1])

    def test_calculate_stats(self):
        self.assertEqual(self.sales.calculate_stats("Price")["max"]["Price"],
                         500)
        self.assertEqual(len(self.sales.calculate_stats()["sum"]), 4)
        self.assertIsNone(self.sales.calculate_stats("NoSuchColumn"))

    def test_change_index(self):
        self.assertEqual(self.sales.change_index().index.tolist(),
                         [50, 800, 180, 2000])

    def test_split_and_concat(self):
        for axis in (0, 1):
            united = self.sales.split_and_concat(axis)[2]
            pd.testing.assert_frame_equal(united, self.sales.df)

    def test_transpose(self):
        self.assertEqual(self.sales.complex_data_transformation().shape,
                         (6, 4))

    def test_locate(self):
        by_loc, by_iloc = self.sales.locate_row(1)
        self.assertTrue(by_loc.equals(by_iloc))
        by_label, by_position = self.sales.locate_column("Price")
        self.assertTrue(by_label.equals(by_position))
        self.assertEqual(self.sales.locate_columns_and_rows_range(
            ["Date", "Price", "Total"], 1, 2).shape, (2, 3))
        self.assertEqual(self.sales.locate_rows_and_columns_range(
            [0, 1, 3], "Date", "Price").shape, (3, 3))
        self.assertIsNone(self.sales.locate_row(100))

    def test_filter_by_mask(self):
        by_mask = self.sales.filter_by_mask([True, False, False, True])
        by_index = self.sales.filter_by_mask([0, 3], is_by_index=True)
        self.assertTrue(by_mask.equals(by_index))

    def test_find_wrong_totals(self):
        self.assertTrue(self.sales.find_wrong_totals().empty)
        self.sales.df.loc[0, "Total"] = 999
        self.assertEqual(self.sales.find_wrong_totals().index.tolist(), [0])

    def test_save_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "result.xlsx")
            self.sales.save_modified_sales_data(path)
            saved = SalesData.Save_Figures(
                folder, self.sales.bar_chart_category_sum())
            self.assertTrue(os.path.exists(path))
            self.assertTrue(os.path.exists(saved[0]))

    def test_random_sale_number(self):
        number, numbers_range = self.sales.random_sale_number("Gmara")
        self.assertEqual(numbers_range, range(4, 1501))
        self.assertIn(number, numbers_range)
        self.assertIsNone(self.sales.random_sale_number("NoSuchProduct"))

    def test_numeric_values(self):
        self.assertEqual(len(self.sales.get_numeric_values()), 16)


if __name__ == "__main__":
    unittest.main()
