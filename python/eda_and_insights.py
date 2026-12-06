"""Validate, analyze, and visualize the electronics sales dataset."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "electronics_sales_returns.csv"
IMAGE_DIR = PROJECT_ROOT / "images"
REQUIRED_COLUMNS = [
    "Transaction_ID",
    "Order_Date",
    "Branch",
    "Product_Category",
    "Brand",
    "Unit_Price_AZN",
    "Quantity",
    "Total_Amount_AZN",
    "Payment_Method",
    "Is_Returned",
    "Return_Reason",
    "Return_Date",
]


def load_and_validate_data() -> pd.DataFrame:
    data = pd.read_csv(DATA_PATH, parse_dates=["Order_Date", "Return_Date"])
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")
    for column in data.columns:
        if pd.api.types.is_string_dtype(data[column].dtype):
            data[column] = data[column].str.strip().replace("", pd.NA)
    if data["Transaction_ID"].duplicated().any():
        raise ValueError("Transaction_ID values must be unique.")
    if data["Order_Date"].isna().any():
        raise ValueError("Order_Date cannot be empty.")

    for column in ["Unit_Price_AZN", "Total_Amount_AZN", "Quantity"]:
        data[column] = pd.to_numeric(data[column], errors="raise")
    if (data["Unit_Price_AZN"] <= 0).any() or (data["Quantity"] <= 0).any():
        raise ValueError("Unit prices and quantities must be positive.")
    if not (data["Is_Returned"].isin(["Yes", "No"])).all():
        raise ValueError("Is_Returned must contain only Yes or No.")

    returned = data["Is_Returned"].eq("Yes")
    if data.loc[returned, "Return_Reason"].isna().any():
        raise ValueError("Returned transactions must have a Return_Reason.")
    if data.loc[~returned, ["Return_Reason", "Return_Date"]].notna().any().any():
        raise ValueError("Non-returned transactions must not have return details.")
    if data["Return_Date"].lt(data["Order_Date"]).fillna(False).any():
        raise ValueError("Return_Date cannot be earlier than Order_Date.")

    expected_total = (data["Unit_Price_AZN"] * data["Quantity"]).round(2)
    if not data["Total_Amount_AZN"].round(2).equals(expected_total):
        raise ValueError("Total_Amount_AZN does not match price multiplied by quantity.")
    return data


def save_charts(data: pd.DataFrame) -> None:
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")

    category_returns = (
        data.assign(Returned=data["Is_Returned"].eq("Yes"))
        .groupby("Product_Category", as_index=False)
        .agg(Return_Rate=("Returned", "mean"))
        .sort_values("Return_Rate", ascending=False)
    )
    figure, axis = plt.subplots(figsize=(9, 5.5))
    sns.barplot(
        data=category_returns,
        x="Product_Category",
        y="Return_Rate",
        hue="Product_Category",
        legend=False,
        ax=axis,
    )
    axis.set_title("Return Rate by Product Category")
    axis.set_xlabel("Product Category")
    axis.set_ylabel("Return Rate (%)")
    axis.set_ylim(0, max(category_returns["Return_Rate"].max() * 1.2, 0.1))
    axis.yaxis.set_major_formatter(lambda value, _: f"{value:.0%}")
    axis.tick_params(axis="x", rotation=20)
    figure.tight_layout()
    figure.savefig(IMAGE_DIR / "return_rate_by_category.png", dpi=180)
    plt.close(figure)

    monthly = (
        data.assign(
            Month=data["Order_Date"].dt.to_period("M").dt.to_timestamp(),
            Return_Loss=data["Total_Amount_AZN"].where(
                data["Is_Returned"].eq("Yes"), 0
            ),
        )
        .groupby("Month", as_index=False)
        .agg(
            Gross_Revenue=("Total_Amount_AZN", "sum"),
            Return_Loss=("Return_Loss", "sum"),
        )
    )
    figure, axis = plt.subplots(figsize=(11, 5.5))
    axis.plot(
        monthly["Month"],
        monthly["Gross_Revenue"],
        marker="o",
        linewidth=2,
        label="Gross Revenue",
    )
    axis.plot(
        monthly["Month"],
        monthly["Return_Loss"],
        marker="o",
        linewidth=2,
        label="Return Loss",
    )
    axis.set_title("Monthly Revenue vs. Return Loss")
    axis.set_xlabel("Month")
    axis.set_ylabel("Amount (AZN)")
    axis.legend(frameon=False)
    figure.autofmt_xdate()
    figure.tight_layout()
    figure.savefig(IMAGE_DIR / "monthly_revenue_vs_returns.png", dpi=180)
    plt.close(figure)

    reasons = (
        data.loc[data["Is_Returned"].eq("Yes"), "Return_Reason"]
        .value_counts()
        .rename_axis("Return_Reason")
        .reset_index(name="Return_Count")
        .sort_values("Return_Count", ascending=True)
    )
    figure, axis = plt.subplots(figsize=(9, 5.5))
    sns.barplot(
        data=reasons,
        x="Return_Count",
        y="Return_Reason",
        hue="Return_Reason",
        legend=False,
        ax=axis,
    )
    axis.set_title("Returned Transactions by Reason")
    axis.set_xlabel("Number of Returns")
    axis.set_ylabel("Return Reason")
    figure.tight_layout()
    figure.savefig(IMAGE_DIR / "return_reasons_breakdown.png", dpi=180)
    plt.close(figure)


def print_summary(data: pd.DataFrame) -> None:
    returned = data["Is_Returned"].eq("Yes")
    gross_revenue = data["Total_Amount_AZN"].sum()
    return_loss = data.loc[returned, "Total_Amount_AZN"].sum()
    net_revenue = gross_revenue - return_loss
    return_rate = returned.mean()
    category_rates = (
        data.assign(Returned=returned)
        .groupby("Product_Category")["Returned"]
        .mean()
        .sort_values(ascending=False)
    )
    reasons = data.loc[returned, "Return_Reason"].value_counts()

    print("ELEKTRONİKA SATIŞLARI VƏ QAYTARMALAR ÜZRƏ HESABAT")
    print("=" * 55)
    print(f"Əməliyyat sayı: {len(data):,}")
    print(f"Ümumi satış gəliri: {gross_revenue:,.2f} AZN")
    print(f"Qaytarmalara görə maliyyə itkisi: {return_loss:,.2f} AZN")
    print(f"Xalis satış gəliri: {net_revenue:,.2f} AZN")
    print(f"Qaytarılma sayı: {int(returned.sum()):,}")
    print(f"Ümumi qaytarılma faizi: {return_rate:.2%}")
    print("\nKateqoriyalar üzrə qaytarılma faizi:")
    for category, rate in category_rates.items():
        print(f"  - {category}: {rate:.2%}")
    print("\nƏn çox rast gəlinən qaytarılma səbəbləri:")
    for reason, count in reasons.items():
        print(f"  - {reason}: {count:,} əməliyyat")
    print(f"\nQrafiklər saxlanıldı: {IMAGE_DIR}")


def main() -> None:
    data = load_and_validate_data()
    save_charts(data)
    print_summary(data)


if __name__ == "__main__":
    main()
