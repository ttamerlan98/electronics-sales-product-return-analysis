"""Generate a reproducible synthetic electronics sales and returns dataset."""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path


SEED = 20261206
TRANSACTION_COUNT = 2500
START_DATE = date(2024, 1, 1)
DATE_RANGE_DAYS = 731
OUTPUT_PATH = Path(__file__).with_name("electronics_sales_returns.csv")

BRANCHES = ["28 May", "Ganjlik", "Nizami", "Sumgayit", "Yasamal"]
PRODUCTS = {
    "Smartphones": {
        "brands": ["Samsung", "Apple", "Xiaomi", "Honor"],
        "price_range": (350, 3200),
        "return_rate": 0.105,
    },
    "Laptops": {
        "brands": ["Lenovo", "HP", "Apple", "ASUS", "Acer"],
        "price_range": (650, 4200),
        "return_rate": 0.135,
    },
    "TVs": {
        "brands": ["Samsung", "LG", "Sony", "Hisense"],
        "price_range": (500, 5500),
        "return_rate": 0.115,
    },
    "Home Appliances": {
        "brands": ["Bosch", "Samsung", "Beko", "LG", "Philips"],
        "price_range": (100, 2800),
        "return_rate": 0.075,
    },
    "Accessories": {
        "brands": ["Anker", "Xiaomi", "Apple", "Baseus", "JBL"],
        "price_range": (15, 450),
        "return_rate": 0.045,
    },
}
PRODUCT_WEIGHTS = [0.34, 0.22, 0.14, 0.18, 0.12]
BRANCH_WEIGHTS = [0.26, 0.24, 0.19, 0.12, 0.19]
PAYMENT_METHODS = ["Cash", "Installment", "Card"]
PAYMENT_WEIGHTS = [0.22, 0.34, 0.44]
RETURN_REASONS = [
    "Factory Defect",
    "Customer Changed Mind",
    "Damaged in Delivery",
    "Wrong Model",
]
RETURN_REASON_WEIGHTS = [0.36, 0.27, 0.20, 0.17]
def create_transaction(index: int, rng: random.Random) -> dict[str, str | int]:
    category = rng.choices(list(PRODUCTS), weights=PRODUCT_WEIGHTS, k=1)[0]
    product = PRODUCTS[category]
    brand = rng.choice(product["brands"])
    low, high = product["price_range"]
    unit_price = round(rng.triangular(low, high, low + (high - low) * 0.38), 2)

    quantity_choices = [1, 2, 3, 4] if category == "Accessories" else [1, 1, 1, 2]
    quantity = rng.choice(quantity_choices)
    payment_method = rng.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS, k=1)[0]
    branch = rng.choices(BRANCHES, weights=BRANCH_WEIGHTS, k=1)[0]
    order_date = START_DATE + timedelta(days=rng.randrange(DATE_RANGE_DAYS))

    return_probability = product["return_rate"]
    if payment_method == "Installment":
        return_probability += 0.035
    if branch in {"Sumgayit", "Nizami"}:
        return_probability += 0.012
    is_returned = rng.random() < return_probability

    return {
        "Transaction_ID": f"TXN{index:06d}",
        "Order_Date": order_date.isoformat(),
        "Branch": branch,
        "Product_Category": category,
        "Brand": brand,
        "Unit_Price_AZN": f"{unit_price:.2f}",
        "Quantity": quantity,
        "Total_Amount_AZN": f"{unit_price * quantity:.2f}",
        "Payment_Method": payment_method,
        "Is_Returned": "Yes" if is_returned else "No",
        "Return_Reason": (
            rng.choices(RETURN_REASONS, weights=RETURN_REASON_WEIGHTS, k=1)[0]
            if is_returned
            else ""
        ),
        "Return_Date": (
            (order_date + timedelta(days=rng.randint(3, 30))).isoformat()
            if is_returned
            else ""
        ),
    }


def main() -> None:
    rng = random.Random(SEED)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    columns = [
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

    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(
            create_transaction(index, rng)
            for index in range(1, TRANSACTION_COUNT + 1)
        )

    print(f"Generated {TRANSACTION_COUNT} transactions: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
