import streamlit as st
import pandas as pd
import folium
from folium.plugins import MarkerCluster
from io import BytesIO

st.set_page_config(page_title="Temperature Map", layout="wide")
st.title("🌡️ Temperature Data Visualizer")

# Upload file
uploaded_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx"])

# Settings
threshold = st.slider("Temperature Threshold (°C)", 0.0, 50.0, 25.0)

# Map setup
tiles = st.selectbox("Map style", ["OpenStreetMap", "CartoDB positron", "Stamen Terrain"])

# Once file is uploaded
if uploaded_file:
    try:
        # Load data
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        # Column selection
        st.sidebar.header("Select Columns")
        lat_col = st.sidebar.selectbox("Latitude Column", df.columns, index=0)
        lon_col = st.sidebar.selectbox("Longitude Column", df.columns, index=1)
        temp_col = st.sidebar.selectbox("Temperature Column", df.columns, index=2)

        # Filter
        df = df[[lat_col, lon_col, temp_col]].dropna()
        df[temp_col] = pd.to_numeric(df[temp_col], errors="coerce")
        df_below = df[df[temp_col] < threshold]
        df_above = df[df[temp_col] > threshold]

        # Stats
        st.success(f"{len(df_below)} data points below {threshold}°C")
        st.warning(f"{len(df_above)} data points above {threshold}°C")

        # Create map
        m = folium.Map(location=[df[lat_col].mean(), df[lon_col].mean()], zoom_start=4, tiles=tiles)
        cluster = MarkerCluster().add_to(m)

        for _, row in df_below.iterrows():
            folium.CircleMarker(
                location=[row[lat_col], row[lon_col]],
                radius=4,
                color="blue",
                fill=True,
                fill_opacity=0.6,
                popup=f"{temp_col}: {row[temp_col]}°C"
            ).add_to(cluster)

        for _, row in df_above.iterrows():
            folium.CircleMarker(
                location=[row[lat_col], row[lon_col]],
                radius=4,
                color="red",
                fill=True,
                fill_opacity=0.6,
                popup=f"{temp_col}: {row[temp_col]}°C"
            ).add_to(cluster)

        # Display map
        st.subheader("Map")
        map_html = m.get_root().render()
        st.components.v1.html(map_html, height=600)

        # Downloads
        st.download_button("Download Below_25 CSV", df_below.to_csv(index=False), "Below_25.csv", "text/csv")
        st.download_button("Download Above_25 CSV", df_above.to_csv(index=False), "Above_25.csv", "text/csv")

    except Exception as e:
        st.error(f"Error processing file: {e}")
