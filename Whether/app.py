"""
app.py
------
Streamlit Real-Time Weather Application
Features:
- Live weather lookup using OpenWeatherMap API
- Celsius / Fahrenheit unit toggle
- Dynamic weather emojis & glassmorphic metric cards
- Interactive 5-day temperature forecast using Plotly
- Flexible API key configuration (Environment, Streamlit Secrets, or Sidebar Input)
"""

import os
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from dotenv import load_dotenv

# Import utility functions from weather_utils.py
from weather_utils import fetch_current_weather, fetch_forecast

# -----------------------------------------------------------------------------
# 1. Application Configuration & Setup
# -----------------------------------------------------------------------------
load_dotenv()  # Load environment variables from .env file if available

st.set_page_config(
    page_title="Real-Time Weather Dashboard",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS styling for a modern, polished look
CUSTOM_CSS = """
<style>
    /* Metric card styling */
    .weather-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        margin-bottom: 15px;
    }
    .main-temp {
        font-size: 3.5rem;
        font-weight: 700;
        margin: 0;
        color: #FFB703;
    }
    .condition-text {
        font-size: 1.25rem;
        font-weight: 500;
        margin-top: 5px;
        text-transform: capitalize;
    }
    .sub-metric-label {
        font-size: 0.85rem;
        color: #A0A0A0;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    .sub-metric-val {
        font-size: 1.5rem;
        font-weight: 600;
        margin-top: 4px;
    }
    .day-card {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 12px;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 2. Sidebar Configuration (API Key & Preferences)
# -----------------------------------------------------------------------------
st.sidebar.title("⚙️ Settings")

# Retrieve API key from environment variable or secrets.toml, if present
default_api_key = os.getenv("OPENWEATHER_API_KEY", "")
if not default_api_key and "OPENWEATHER_API_KEY" in st.secrets:
    default_api_key = st.secrets["OPENWEATHER_API_KEY"]

# Allow manual API Key entry if not pre-configured
api_key = st.sidebar.text_input(
    "OpenWeatherMap API Key",
    value=default_api_key,
    type="password",
    help="Enter your free API key from https://home.openweathermap.org/api_keys"
)

# Celsius / Fahrenheit Toggle
unit_selection = st.sidebar.radio(
    "Select Temperature Unit:",
    options=["Celsius (°C)", "Fahrenheit (°F)"],
    index=0
)
unit_code = "metric" if "Celsius" in unit_selection else "imperial"

st.sidebar.markdown("---")
st.sidebar.info(
    "💡 **Quick Tip:** Free OpenWeatherMap API keys take ~10-15 minutes to activate after sign-up."
)


# -----------------------------------------------------------------------------
# 3. Main Interface Header & Search Input
# -----------------------------------------------------------------------------
st.title("🌤️ Real-Time Weather Dashboard")
st.markdown("Stay updated with accurate weather metrics and 5-day forecast predictions.")

# Search bar layout
col_search, col_btn = st.columns([4, 1])

with col_search:
    city_input = st.text_input(
        "Enter City Name",
        value="London",
        placeholder="e.g. New York, Tokyo, Paris, Mumbai...",
        label_visibility="collapsed"
    )

with col_btn:
    search_clicked = st.button("🔍 Search", use_container_width=True)


# -----------------------------------------------------------------------------
# 4. Fetch & Render Weather Data
# -----------------------------------------------------------------------------
if city_input:
    if not api_key:
        st.warning(
            "🔑 **API Key Required**: Please enter your OpenWeatherMap API key in the sidebar, "
            "or configure `OPENWEATHER_API_KEY` in your `.env` file or `secrets.toml`."
        )
    else:
        with st.spinner(f"Fetching weather for **{city_input.title()}**..."):
            # Fetch current weather and forecast parallelly/sequentially
            current_data = fetch_current_weather(city_input, api_key, units=unit_code)
            forecast_data = fetch_forecast(city_input, api_key, units=unit_code)

        # Check for errors in current weather response
        if "error" in current_data:
            st.error(f"❌ {current_data['error']}")
        else:
            # -----------------------------------------------------------------
            # 5. Display Current Weather Metrics
            # -----------------------------------------------------------------
            temp_unit = current_data["units"]["temp"]
            speed_unit = current_data["units"]["speed"]

            st.markdown(f"### 📍 Current Weather in **{current_data['city']}, {current_data['country']}**")

            # Main Grid Layout: Primary Hero Temp + 4 Key Metrics
            hero_col, m1, m2, m3, m4 = st.columns([2.5, 1.2, 1.2, 1.2, 1.2])

            with hero_col:
                st.markdown(
                    f"""
                    <div class="weather-card">
                        <div style="font-size: 3rem;">{current_data['emoji']}</div>
                        <div class="main-temp">{current_data['temp']}{temp_unit}</div>
                        <div class="condition-text">{current_data['description']}</div>
                        <div style="color: #888; font-size: 0.9rem; margin-top: 4px;">
                            Feels like {current_data['feels_like']}{temp_unit}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with m1:
                st.markdown(
                    f"""
                    <div class="weather-card">
                        <div class="sub-metric-label">💧 Humidity</div>
                        <div class="sub-metric-val">{current_data['humidity']}%</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with m2:
                st.markdown(
                    f"""
                    <div class="weather-card">
                        <div class="sub-metric-label">💨 Wind Speed</div>
                        <div class="sub-metric-val">{current_data['wind_speed']} <span style="font-size:0.9rem">{speed_unit}</span></div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with m3:
                st.markdown(
                    f"""
                    <div class="weather-card">
                        <div class="sub-metric-label">🌅 Sunrise</div>
                        <div class="sub-metric-val" style="font-size: 1.1rem; margin-top: 10px;">{current_data['sunrise']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with m4:
                st.markdown(
                    f"""
                    <div class="weather-card">
                        <div class="sub-metric-label">🌇 Sunset</div>
                        <div class="sub-metric-val" style="font-size: 1.1rem; margin-top: 10px;">{current_data['sunset']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.markdown("---")

            # -----------------------------------------------------------------
            # 6. Display 5-Day Forecast Chart (Plotly)
            # -----------------------------------------------------------------
            if "error" not in forecast_data and forecast_data.get("success"):
                df_forecast = forecast_data["df"]
                daily_summary = forecast_data["daily_summary"]

                st.subheader("📈 5-Day Temperature Trend")

                # Build line chart using Plotly Graph Objects
                fig = go.Figure()

                # Add Temperature Line
                fig.add_trace(go.Scatter(
                    x=df_forecast['datetime_str'],
                    y=df_forecast['temp'],
                    mode='lines+markers',
                    name=f'Temperature ({temp_unit})',
                    line=dict(color='#FFB703', width=3, shape='spline'),
                    marker=dict(size=6, color='#FB8500'),
                    hovertemplate='<b>%{x}</b><br>Temp: %{y}' + temp_unit + '<br>Condition: %{customdata}<extra></extra>',
                    customdata=df_forecast['description']
                ))

                # Add Feels Like Line
                fig.add_trace(go.Scatter(
                    x=df_forecast['datetime_str'],
                    y=df_forecast['feels_like'],
                    mode='lines',
                    name=f'Feels Like ({temp_unit})',
                    line=dict(color='#219EBC', width=2, dash='dash'),
                    hovertemplate='Feels Like: %{y}' + temp_unit + '<extra></extra>'
                ))

                # Configure chart layout aesthetics
                fig.update_layout(
                    title=dict(text="3-Hour Interval Forecast", font=dict(size=14, color="#A0A0A0")),
                    xaxis=dict(
                        title="Date & Time",
                        showgrid=False,
                        tickangle=-45,
                        nticks=12
                    ),
                    yaxis=dict(
                        title=f"Temperature ({temp_unit})",
                        showgrid=True,
                        gridcolor='rgba(255, 255, 255, 0.1)'
                    ),
                    hovermode="x unified",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    margin=dict(l=20, r=20, t=40, b=80),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    height=380
                )

                st.plotly_chart(fig, use_container_width=True)

                # -------------------------------------------------------------
                # 7. Daily Forecast Cards
                # -------------------------------------------------------------
                st.subheader("📅 5-Day Daily Breakdown")
                day_cols = st.columns(len(daily_summary))

                for idx, day_info in enumerate(daily_summary):
                    with day_cols[idx]:
                        st.markdown(
                            f"""
                            <div class="day-card">
                                <div style="font-weight: 600; font-size: 0.95rem; margin-bottom: 5px;">{day_info['day']}</div>
                                <div style="font-size: 2rem;">{day_info['emoji']}</div>
                                <div style="font-weight: 700; color: #FFB703; margin-top: 5px;">
                                    {round(day_info['max_temp'])}{temp_unit}
                                </div>
                                <div style="font-size: 0.85rem; color: #888;">
                                    Min: {round(day_info['min_temp'])}{temp_unit}
                                </div>
                                <div style="font-size: 0.8rem; color: #AAA; margin-top: 4px;">
                                    💧 {day_info['avg_humidity']}%
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
            else:
                st.warning("Could not render forecast chart due to API response issue.")
