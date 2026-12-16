import pandas as pd
import plotly.express as px

# 1. Load datasets
sales = pd.read_csv("store_sales_india.csv")
coords = pd.read_csv("city_coordinates.csv")

sales["order_date"] = pd.to_datetime(sales["order_date"])
sales["year"] = sales["order_date"].dt.year

# 2. Aggregate State Metrics
state_summary = sales.groupby(["state", "region"], as_index=False).agg(
    total_sales_inr=("sales_inr", "sum"),
    total_profit_inr=("profit_inr", "sum"),
    total_orders=("order_id", "nunique"),
    total_customers=("customer_id", "nunique"),
    avg_discount=("discount", "mean")
)

yearly = sales.pivot_table(index="state", columns="year", values="sales_inr", aggfunc="sum").reset_index()
yearly.columns = ["state", "sales_2024", "sales_2025"]
yearly["yoy_growth_pct"] = ((yearly["sales_2025"] - yearly["sales_2024"]) / yearly["sales_2024"]) * 100

state_summary = state_summary.merge(yearly, on="state")
state_summary["sales_per_customer"] = state_summary["total_sales_inr"] / state_summary["total_customers"]
state_summary["profit_margin_pct"] = (state_summary["total_profit_inr"] / state_summary["total_sales_inr"]) * 100
state_summary.to_csv("state_geospatial_summary.csv", index=False)

# 3. Build Interactive Plotly Bubble Map (with Legend & Color Scale)
city_summary = sales.groupby(["city", "state", "region"], as_index=False).agg(
    total_sales_inr=("sales_inr", "sum"),
    total_profit_inr=("profit_inr", "sum"),
    total_customers=("customer_id", "nunique")
)
city_summary["sales_per_customer"] = city_summary["total_sales_inr"] / city_summary["total_customers"]
city_map = city_summary.merge(coords, on=["city", "state", "region"])

fig = px.scatter_geo(
    city_map,
    lat="latitude",
    lon="longitude",
    size="total_sales_inr",
    color="sales_per_customer",
    color_continuous_scale="YlOrRd",
    hover_name="city",
    hover_data={
        "state": True,
        "total_sales_inr": ":,.0f",
        "total_profit_inr": ":,.0f",
        "total_customers": True,
        "sales_per_customer": ":,.0f",
        "latitude": False,
        "longitude": False
    },
    labels={
        "total_sales_inr": "Total Sales (INR)",
        "sales_per_customer": "Demand: Sales/Customer (INR)"
    },
    scope="asia",
    title="India Geospatial Sales & Expansion Opportunity Map (2024–2025)"
)
fig.update_geos(fitbounds="locations", visible=True, showcountries=True, countrycolor="Black")
fig.write_html("india_sales_expansion_map.html")
print("[✔] Saved 'state_geospatial_summary.csv' and 'india_sales_expansion_map.html'")