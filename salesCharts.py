"""Task 6 - charts: 7 of Matplotlib (one is in SalesData) and 5 of Seaborn."""
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.ticker import StrMethodFormatter

BLUE, RED = "#257de0", "#dc3c3d"
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
MONEY = StrMethodFormatter("{x:,.0f}")


def _new_chart(title, xlabel="", ylabel=""):
    """Return a figure and axes with titles, the same style for all."""
    figure, axes = plt.subplots(figsize=(8, 5))
    axes.set(title=title, xlabel=xlabel, ylabel=ylabel)
    axes.spines[["top", "right"]].set_visible(False)
    return figure, axes


def _set_labels(axes, xlabel, ylabel):
    """Set the labels again, because Seaborn replaces them."""
    axes.set(xlabel=xlabel, ylabel=ylabel)


# ---------- Matplotlib ----------
def line_month_sales(sales):
    """Line plot - total sales of each month."""
    months = sales._calculate_total_sales_per_month()
    figure, axes = _new_chart("Total sales per month", "Month", "Total")
    axes.plot(months.index, months.values, color=BLUE, linewidth=2,
              marker="o", markersize=8)
    axes.set_ylim(bottom=0)
    axes.yaxis.set_major_formatter(MONEY)
    return figure


def barh_product_sales(sales):
    """Horizontal bar plot - total sales of each product."""
    totals = sales.calculate_total_sales().sort_values()
    figure, axes = _new_chart("Total sales per product", "Total")
    bars = axes.barh(totals.index, totals.values, height=0.6, color=BLUE)
    axes.bar_label(bars, fmt="{:,.0f}", padding=4)
    axes.xaxis.set_major_formatter(MONEY)
    return figure


def hist_quantity(sales):
    """Histogram - how many units are bought in one sale."""
    figure, axes = _new_chart("Units in one sale", "Units", "Sales")
    axes.hist(sales.df["Quantity"], bins=range(0, 35, 5), color=BLUE,
              edgecolor="white", linewidth=2)
    return figure


def pie_product_share(sales):
    """Pie chart - the part of each product in the total sales."""
    totals = sales.calculate_total_sales()
    figure, axes = _new_chart("Share of total sales")
    labels = ["{} {:.1%}".format(product, part)
              for product, part in (totals / totals.sum()).items()]
    axes.pie(totals.values, labels=labels, colors=COLORS,
             wedgeprops={"edgecolor": "white", "linewidth": 2})
    return figure


def scatter_wrong_totals(sales):
    """Scatter plot - helps to find rows with a wrong Total."""
    data = sales.df
    expected = data["Price"] * data["Quantity"]
    wrong = data["Total"] != expected
    figure, axes = _new_chart("Rows where Total is not Price * Quantity",
                              "Price * Quantity", "Total - Price * Quantity")
    axes.scatter(expected[~wrong], (data["Total"] - expected)[~wrong],
                 s=50, color=BLUE, edgecolor="white", label="correct")
    axes.scatter(expected[wrong], (data["Total"] - expected)[wrong],
                 s=70, color=RED, marker="X", edgecolor="white",
                 label="wrong")
    axes.xaxis.set_major_formatter(MONEY)
    axes.yaxis.set_major_formatter(MONEY)
    axes.legend()
    return figure


def area_cumulative_sales(sales):
    """Area plot - cumulative sales of the products, one above another."""
    table = sales.calculate_cumulative_sales()
    figure, axes = _new_chart("Cumulative sales per product",
                              "Month", "Cumulative total")
    bottom = np.zeros(len(table))
    for product, color in zip(table.columns, COLORS):
        top = bottom + table[product].to_numpy()
        axes.fill_between(table.index, bottom, top, color=color,
                          edgecolor="white", linewidth=2, label=product)
        bottom = top
    axes.yaxis.set_major_formatter(MONEY)
    handles, labels = axes.get_legend_handles_labels()
    axes.legend(handles[::-1], labels[::-1], loc="upper left")
    return figure


# ---------- Seaborn ----------
def barplot_black_friday(sales):
    """Bar plot - average price against the BLACK FRIDAY price."""
    prices = sales.df.rename(columns={"Price": "Regular",
                                      "BlackFridayPrice": "Black Friday"})
    prices = prices.melt("Product", ["Regular", "Black Friday"],
                         "Price type", "Price")
    figure, axes = _new_chart("Average price, regular and Black Friday")
    sns.barplot(prices, x="Product", y="Price", hue="Price type",
                errorbar=None, palette=COLORS[:2], saturation=1,
                edgecolor="white", linewidth=2, ax=axes)
    _set_labels(axes, "Product", "Average price")
    return figure


def boxplot_totals(sales):
    """Box plot - the spread of the payments of each product."""
    figure, axes = _new_chart("Payment for one sale, by product")
    sns.boxplot(sales.df, x="Product", y="Total", width=0.5,
                color="#84b9f3", ax=axes)
    axes.yaxis.set_major_formatter(MONEY)
    _set_labels(axes, "Product", "Total")
    return figure


def heatmap_month_product(sales):
    """Heatmap - units sold of each product in each month."""
    table = sales.df.pivot_table(index="Product",
                                 columns=sales.df["Date"].dt.strftime("%Y-%m"),
                                 values="Quantity", aggfunc="sum",
                                 fill_value=0)
    figure, axes = _new_chart("Units sold, by product and month")
    sns.heatmap(table, annot=True, fmt=".0f", cmap="Blues", linewidths=2,
                cbar_kws={"label": "Units"}, ax=axes)
    _set_labels(axes, "Month", "Product")
    return figure


def regplot_price_total(sales):
    """Regression plot - the connection between price and payment."""
    figure, axes = _new_chart("Price and payment for one sale")
    sns.regplot(sales.df, x="Price", y="Total", color=BLUE,
                line_kws={"color": COLORS[1], "linewidth": 2}, ax=axes)
    axes.yaxis.set_major_formatter(MONEY)
    _set_labels(axes, "Price", "Total")
    return figure


def countplot_price_category(sales):
    """Count plot - number of sales in each price category."""
    figure, axes = _new_chart("Number of sales per price category")
    sns.countplot(sales.df, x="PriceCategory", width=0.6, color=BLUE,
                  saturation=1, ax=axes)
    axes.bar_label(axes.containers[0])
    _set_labels(axes, "Price category", "Sales")
    return figure


def create_all_charts(sales):
    """Return a dictionary of {name: figure} with all the 12 charts."""
    charts = [line_month_sales, barh_product_sales, hist_quantity,
              pie_product_share, scatter_wrong_totals, area_cumulative_sales,
              barplot_black_friday, boxplot_totals, heatmap_month_product,
              regplot_price_total, countplot_price_category]
    figures = {"bar_category_sum": sales.bar_chart_category_sum()}
    figures.update({chart.__name__: chart(sales) for chart in charts})
    return figures
