import streamlit as st
import pandas as pd
import cv2
import numpy as np
from PIL import Image
from utils.prediction import calculate_range
from utils.image_processing import get_road_condition
from utils.charging import suggest_charging
st.set_page_config(page_title="DriveSenseEV", layout="wide")

# ---------- STYLE ----------
st.markdown("""
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 0rem;
    }
    </style>
""", unsafe_allow_html=True)

# ---------- SESSION ----------
if "page" not in st.session_state:
    st.session_state.page = "input"

# ---------- IMAGE PROCESSING ----------


# ---------- INPUT PAGE ----------
if st.session_state.page == "input":

    st.title("🚗 DriveSenseEV")
    st.subheader("Smart EV Range Prediction")

    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.markdown("### 📷 Upload Road Image")
        image = st.file_uploader("Upload Image", type=["jpg", "png", "jpeg"])

        if image:
            st.image(image, use_container_width=True)

    with col2:
        st.markdown("### ⚙️ Input Parameters")

        battery = st.number_input(
            "🔋 Battery (%)",
            min_value=0,
            max_value=100,
            step=1,
            value=None,
            placeholder="Enter battery percentage"
        )
        if battery is not None:
            st.progress(int(battery))
        else:
            st.progress(0)

        start = st.text_input("📍 Start Location", placeholder="Enter city name")
        end = st.text_input("📍 Destination", placeholder="Enter city name")
        distance_input = st.number_input(
            "📏 Distance (km)",
            min_value=1,
            step=1,
            value=None,
            placeholder="Enter distance"
        )

        if st.button("🚀 Run Prediction", use_container_width=True):

            if image is None:
                st.warning("Please upload an image")
            else:
                road_surface, road_value = get_road_condition(image)

                st.session_state.battery = battery
                st.session_state.start = start
                st.session_state.end = end
                st.session_state.distance = distance_input
                st.session_state.road_surface = road_surface
                st.session_state.road_value = road_value

                st.session_state.page = "result"
                st.rerun()


# ---------- RESULT PAGE ----------
elif st.session_state.page == "result":

    st.markdown("## 📊 Results")

    battery = st.session_state.battery
    road_surface = st.session_state.road_surface
    road_value = st.session_state.road_value

    # Simulated route distance
    route_distance = st.session_state.distance
    distance_text = f"{route_distance} km"

    # Battery capacity (kWh)
    battery_capacity = 50
    remaining_energy = battery_capacity * (battery / 100)

    speeds = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]

    data = []

    for speed in speeds:

        # Road impact
        if road_surface == "Smooth":
            factor = 0.85
        elif road_surface == "Normal":
            factor = 1.0
        else:
            factor = 1.3

        # Energy consumption model
        range_km = calculate_range(battery, speed, road_surface)

        data.append([speed, round(range_km, 2)])

    df = pd.DataFrame(data, columns=["Speed", "Distance"])

    # ---------- METRICS ----------
    m1, m2, m3 = st.columns(3)
    m1.metric("🔋 Battery", f"{battery}%")
    m2.metric("🛣 Road", road_surface)
    m3.metric("📏 Distance", distance_text)

    # ---------- INFO ----------
    st.info(f"AI Confidence: {round(road_value,2)}%")

    # ---------- WARNINGS ----------
    if battery < 30:
        st.error("⚠️ Low Battery! Consider charging.")

    if road_surface == "Rough":
        st.warning("⚠️ Rough road detected → Range decreases")

    # ---------- LAYOUT ----------
    col1, col2 = st.columns([1, 2])

    with col1:
        st.dataframe(df, height=335, use_container_width=True)

    with col2:
        st.line_chart(df.set_index("Speed"), use_container_width=True)

    # ---------- BEST SPEED ----------
    best_speed = df.loc[df["Distance"].idxmax()]["Speed"]
    best_range = df["Distance"].max()

    st.success(f"🚀 Best Speed: {best_speed} km/h | Max Range: {best_range} km")

        # ---------- TRAVEL POSSIBILITY CHECK ----------

    possible_speeds = df[df["Distance"] >= route_distance]

    if not possible_speeds.empty:

        max_speed = possible_speeds["Speed"].max()

        st.success(
            f"✅ Trip is POSSIBLE with current battery.\n\n"
            f"Maximum speed possible: {max_speed} km/h"
        )

    else:

        st.error(
            "❌ Trip is NOT POSSIBLE with current battery.\n\n"
            "Please charge your EV or reduce trip distance."
        )
    # ---------- BACK ----------
    if st.button("⬅ Back"):
        st.session_state.page = "input"
        st.rerun()