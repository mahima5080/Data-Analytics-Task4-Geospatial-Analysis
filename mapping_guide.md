# Making the map

## Looker Studio
1. Upload store_sales_india.csv to Google Sheets, then in Looker Studio: Create > Data source > Google Sheets.
2. Set the type of `state` to Geo > Country subdivision (1st level).
3. Insert > Geo chart (or Google Maps > Filled area map). Geo dimension: state. Metric: SUM(sales_inr). Zoom area: India.

## Tableau Public
1. Connect to the CSV (Text file). Right-click `state` > Geographic Role > State/Province.
2. Double-click `state`; if Tableau asks, set the country to India (Map > Edit Locations).
3. Drag sales_inr to Color. Choose a sequential colour palette and show the legend.

## Power BI Desktop
1. Get data > Text/CSV. In the Data view, select `state` and set Column tools > Data category: State or Province.
2. Use the Filled map or Azure map visual. Add a column with the value "India" as a country, if locations are placed wrongly.

## Python (plotly)
Plotly has no built-in India state shapes, so the simplest map is a bubble map with city_coordinates.csv:
```python
import pandas as pd, plotly.express as px
s = pd.read_csv('store_sales_india.csv'); c = pd.read_csv('city_coordinates.csv')
city = s.groupby('city', as_index=False).sales_inr.sum().merge(c, on='city')
fig = px.scatter_geo(city, lat='latitude', lon='longitude', size='sales_inr', color='sales_inr', hover_name='city',
                     scope='asia', title='Sales by city, 2024-2025')
fig.update_geos(fitbounds='locations'); fig.show()
```

## Demand and presence: some ideas (pick yours and write it down)
- Presence: number of customers, or number of orders, in the state.
- Demand: sales per customer, average order value, or sales growth from 2024 to 2025.
- A state with high demand but low presence is a candidate for expansion; low or negative profit is a reason for caution.
