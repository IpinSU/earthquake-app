import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import datetime
import pytz

import cv2
import tkinter as tk
from tkinter import Label, Button
from PIL import Image, ImageTk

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

# Inisialisasi jendela utama
window = tk.Tk()
window.title("Webcam Viewer")
window.geometry("800x600")

# Variabel global
cap = None
running = False

# Label untuk menampilkan frame
label = Label(window)
label.pack()

def start_camera():
    global cap, running
    if running:
        return  # Jika sudah jalan, jangan buka ulang
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Kamera tidak dapat dibuka.")
        return
    running = True
    show_frame()

def stop_camera():
    global cap, running
    running = False
    if cap is not None:
        cap.release()
        cap = None
    label.config(image='')  # Bersihkan tampilan

def show_frame():
    global cap, running
    if running and cap is not None:
        ret, frame = cap.read()
        if ret:
            # Ubah BGR (OpenCV) ke RGB (Tkinter)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(image=img)
            label.imgtk = imgtk
            label.configure(image=imgtk)
        label.after(10, show_frame)

# Tombol kontrol kamera
btn_start = Button(window, text="Start Camera", command=start_camera, bg="green", fg="white", font=("Arial", 12, "bold"))
btn_start.pack(pady=10)

btn_stop = Button(window, text="Stop Camera", command=stop_camera, bg="red", fg="white", font=("Arial", 12, "bold"))
btn_stop.pack(pady=10)

# Jalankan GUI
window.mainloop()
