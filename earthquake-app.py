import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import datetime
import pytz

import cv2
from PIL import Image
import numpy as np
import time

# Function to fetch earthquake data
def fetch_earthquake_data(url):
    response = requests.get(url)
    data = response.json()
    
    # Parse the data
    features = data['features']
    earthquakes = []
    for feature in features:
        properties = feature['properties']
        geometry = feature['geometry']
        utc_time = pd.to_datetime(properties['time'], unit='ms')
        local_time = utc_time.tz_localize('UTC').tz_convert(pytz.timezone('America/Los_Angeles'))  # Convert to local timezone
        earthquakes.append({
            "place": properties['place'],
            "magnitude": properties['mag'],
            "time_utc": utc_time,
            "time_local": local_time,
            "latitude": geometry['coordinates'][1],
            "longitude": geometry['coordinates'][0]
        })
    
    return pd.DataFrame(earthquakes)

# Fetch real-time earthquake data
realtime_url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson"
realtime_earthquake_data = fetch_earthquake_data(realtime_url)

# Fetch historical earthquake data
historical_url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_month.geojson"
historical_earthquake_data = fetch_earthquake_data(historical_url)

# Streamlit app layout
st.title("Aplikasi Web Monitoring Gempa Real-Time")
st.markdown("Aplikasi ini menampilkan data gempa bumi secara real-time dan historis dari Survei Geologi Amerika Serikat (USGS).")

# Filter by magnitude
min_magnitude = st.slider("Minimum Magnitude", min_value=0.0, max_value=10.0, value=1.0, step=0.1)
filtered_realtime_data = realtime_earthquake_data[realtime_earthquake_data["magnitude"] >= min_magnitude]
filtered_historical_data = historical_earthquake_data[historical_earthquake_data["magnitude"] >= min_magnitude]

# Create a Plotly map for real-time earthquakes
fig_realtime = px.scatter_mapbox(
    filtered_realtime_data,
    lat="latitude",
    lon="longitude",
    size="magnitude",
    color="magnitude",
    hover_name="place",
    hover_data={"time_utc": True, "time_local": True, "magnitude": True},
    zoom=1,
    height=600,
    title="Gempa Bumi Terkini (Dalam 60 Menit Terakhir)"
)

# Create a Plotly map for historical earthquakes
fig_historical = px.scatter_mapbox(
    filtered_historical_data,
    lat="latitude",
    lon="longitude",
    size="magnitude",
    color="magnitude",
    hover_name="place",
    hover_data={"time_utc": True, "time_local": True, "magnitude": True},
    zoom=1,
    height=600,
    title="Gempa Bumi Historis (Bulan Lalu)"
)

fig_realtime.update_layout(mapbox_style="open-street-map")
fig_historical.update_layout(mapbox_style="open-street-map")

# Display the maps
st.plotly_chart(fig_realtime)
st.plotly_chart(fig_historical)

# Display the filtered raw data
st.subheader("Data Gempa Bumi Real-Time yang Disaring")
st.write(filtered_realtime_data)

st.subheader("Data Gempa Bumi Historis yang Disaring")
st.write(filtered_historical_data)

# Additional Information
st.sidebar.subheader("Tentang Aplikasi Ini")
st.sidebar.info(
    """
    Aplikasi ini mengambil data gempa bumi secara real-time dan historis dari API USGS dan menampilkannya pada peta interaktif.
    Gunakan penggeser untuk menyaring gempa bumi berdasarkan magnitudonya. Waktu ditampilkan dalam format UTC dan waktu lokal.
    """
)

st.set_page_config(page_title="Webcam Stream", page_icon="📷", layout="centered")

st.title("📷 Aplikasi Webcam di Browser")
st.write("Klik tombol di bawah untuk mengaktifkan atau menonaktifkan kamera.")

# Tombol kontrol
start = st.button("▶️ Aktifkan Kamera")
stop = st.button("⏹️ Nonaktifkan Kamera")

# Tempat untuk menampilkan video
frame_placeholder = st.empty()

# Variabel status kamera
if "camera_running" not in st.session_state:
    st.session_state.camera_running = False

# Jika tombol aktif ditekan
if start:
    st.session_state.camera_running = True

# Jika tombol nonaktif ditekan
if stop:
    st.session_state.camera_running = False
    frame_placeholder.empty()
    st.warning("Kamera telah dimatikan.")

# Jalankan kamera jika aktif
if st.session_state.camera_running:
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        st.error("Tidak dapat membuka kamera. Pastikan kamera tersedia.")
        st.session_state.camera_running = False
    else:
        st.info("Kamera aktif. Tekan tombol 'Nonaktifkan Kamera' untuk berhenti.")

        while st.session_state.camera_running:
            ret, frame = cap.read()
            if not ret:
                st.error("Gagal membaca frame dari kamera.")
                break

            # Konversi warna BGR (OpenCV) ke RGB (Streamlit)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)

            # Tampilkan frame ke browser
            frame_placeholder.image(img, channels="RGB")

            # Tambahkan delay ringan agar tidak terlalu berat
            time.sleep(0.03)

        cap.release()
