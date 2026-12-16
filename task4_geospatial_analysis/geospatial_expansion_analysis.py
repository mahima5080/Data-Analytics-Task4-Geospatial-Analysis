"""
Task 4: Geospatial Data Analysis & Retail Expansion Mapping
Analyzes location-based sales demand vs. existing store presence to identify
optimal areas for business expansion and generates an interactive Folium map.
"""

import pandas as pd
import numpy as np
import folium
from folium.plugins import HeatMap

def generate_geospatial_sales_data():
    """Creates realistic location-based sales demand and store presence telemetry."""
    locations = [
        {"City": "New York", "State": "NY", "Zip": "10001", "Lat": 40.7128, "Lon": -74.0060, "Online_Sales_USD": 2150000, "Existing_Stores": 5, "Population_K": 8336},
        {"City": "Los Angeles", "State": "CA", "Zip": "90001", "Lat": 34.0522, "Lon": -118.2437, "Online_Sales_USD": 1980000, "Existing_Stores": 1, "Population_K": 3898},
        {"City": "Chicago", "State": "IL", "Zip": "60601", "Lat": 41.8781, "Lon": -87.6298, "Online_Sales_USD": 1650000, "Existing_Stores": 0, "Population_K": 2746},
        {"City": "Austin", "State": "TX", "Zip": "73301", "Lat": 30.2672, "Lon": -97.7431, "Online_Sales_USD": 1420000, "Existing_Stores": 0, "Population_K": 961},
        {"City": "Houston", "State": "TX", "Zip": "77001", "Lat": 29.7604, "Lon": -95.3698, "Online_Sales_USD": 1350000, "Existing_Stores": 3, "Population_K": 2304},
        {"City": "Seattle", "State": "WA", "Zip": "98101", "Lat": 47.6062, "Lon": -122.3321, "Online_Sales_USD": 1280000, "Existing_Stores": 0, "Population_K": 737},
        {"City": "Phoenix", "State": "AZ", "Zip": "85001", "Lat": 33.4484, "Lon": -112.0740, "Online_Sales_USD": 980000, "Existing_Stores": 2, "Population_K": 1608},
        {"City": "Miami", "State": "FL", "Zip": "33101", "Lat": 25.7617, "Lon": -80.1918, "Online_Sales_USD": 1190000, "Existing_Stores": 2, "Population_K": 442},
        {"City": "Denver", "State": "CO", "Zip": "80201", "Lat": 39.7392, "Lon": -104.9903, "Online_Sales_USD": 890000, "Existing_Stores": 1, "Population_K": 715},
        {"City": "Atlanta", "State": "GA", "Zip": "30301", "Lat": 33.7490, "Lon": -84.3880, "Online_Sales_USD": 1120000, "Existing_Stores": 2, "Population_K": 498},
        {"City": "Boston", "State": "MA", "Zip": "02101", "Lat": 42.3601, "Lon": -71.0589, "Online_Sales_USD": 1050000, "Existing_Stores": 2, "Population_K": 675},
        {"City": "Dallas", "State": "TX", "Zip": "75201", "Lat": 32.7767, "Lon": -96.7970, "Online_Sales_USD": 1240000, "Existing_Stores": 3, "Population_K": 1304},
        {"City": "San Diego", "State": "CA", "Zip": "92101", "Lat": 32.7157, "Lon": -117.1611, "Online_Sales_USD": 870000, "Existing_Stores": 1, "Population_K": 1386},
        {"City": "Minneapolis", "State": "MN", "Zip": "55401", "Lat": 44.9778, "Lon": -93.2650, "Online_Sales_USD": 760000, "Existing_Stores": 1, "Population_K": 429},
        {"City": "Nashville", "State": "TN", "Zip": "37201", "Lat": 36.1627, "Lon": -86.7816, "Online_Sales_USD": 810000, "Existing_Stores": 1, "Population_K": 689}
    ]
    df = pd.DataFrame(locations)
    df.to_csv("raw_geospatial_sales.csv", index=False)
    return df

def analyze_and_map_expansion(df):
    """Calculates Unmet Demand / Expansion Score and generates an interactive Folium map."""
    # Unmet Demand per Store (adds +0.5 smoothing factor to handle 0-store regions)
    df["Demand_Per_Store_USD"] = np.round(df["Online_Sales_USD"] / (df["Existing_Stores"] + 0.5), 2)

    # Normalize Expansion Opportunity Score (0 - 100 scale)
    min_d = df["Demand_Per_Store_USD"].min()
    max_d = df["Demand_Per_Store_USD"].max()
    df["Expansion_Opportunity_Score"] = np.round(((df["Demand_Per_Store_USD"] - min_d) / (max_d - min_d)) * 100, 1)

    df = df.sort_values(by="Expansion_Opportunity_Score", ascending=False).reset_index(drop=True)

    # Flag Top 3 Recommended Expansion Markets
    df["Expansion_Status"] = [
        "TOP TARGET: Recommended New Store" if i < 3
        else ("Monitor / Secondary Growth" if row["Expansion_Opportunity_Score"] >= 35 else "Well-Served Market")
        for i, row in df.iterrows()
    ]

    # Export Data Reports
    df.to_csv("geospatial_expansion_report.csv", index=False)
    df.to_excel("geospatial_expansion_report.xlsx", index=False)

    # Build Interactive Folium Map centered on the US
    expansion_map = folium.Map(location=[39.5, -98.35], zoom_start=4, tiles="CartoDB positron")

    # Add Sales Demand Heatmap Layer
    heat_data = [[row["Lat"], row["Lon"], row["Online_Sales_USD"] / 100000] for _, row in df.iterrows()]
    HeatMap(heat_data, radius=28, blur=18, max_zoom=6).add_to(expansion_map)

    # Add Interactive City Markers
    for _, row in df.iterrows():
        if "TOP TARGET" in row["Expansion_Status"]:
            marker_color = "red"
            icon_type = "star"
        elif row["Existing_Stores"] == 0:
            marker_color = "orange"
            icon_type = "info-sign"
        else:
            marker_color = "green"
            icon_type = "shopping-cart"

        popup_html = f"""
        <div style="font-family: Arial; width: 220px;">
            <h4 style="margin-bottom: 4px;">{row['City']}, {row['State']} ({row['Zip']})</h4>
            <b>Status:</b> {row['Expansion_Status']}<br>
            <b>Online Demand:</b> ${row['Online_Sales_USD']:,.0f}<br>
            <b>Existing Stores:</b> {row['Existing_Stores']}<br>
            <b>Opportunity Score:</b> {row['Expansion_Opportunity_Score']} / 100
        </div>
        """
        folium.Marker(
            location=[row["Lat"], row["Lon"]],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=f"{row['City']}, {row['State']} — Score: {row['Expansion_Opportunity_Score']}",
            icon=folium.Icon(color=marker_color, icon=icon_type)
        ).add_to(expansion_map)

    expansion_map.save("expansion_heatmap.html")

    print("\n========================================================")
    print("     GEOSPATIAL EXPANSION ANALYSIS — TOP 3 LOCATIONS")
    print("========================================================")
    for idx, row in df.head(3).iterrows():
        print(f"#{idx+1} {row['City']}, {row['State']} (ZIP {row['Zip']})")
        print(f"    Online Demand: ${row['Online_Sales_USD']:,.0f} | Stores: {row['Existing_Stores']} | Score: {row['Expansion_Opportunity_Score']}/100")
    print("\n[✔] Exported 'geospatial_expansion_report.csv', 'geospatial_expansion_report.xlsx', and 'expansion_heatmap.html'")
    print("========================================================\n")

if __name__ == "__main__":
    geo_df = generate_geospatial_sales_data()
    analyze_and_map_expansion(geo_df)