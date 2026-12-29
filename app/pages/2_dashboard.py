import requests
import pandas as pd
import streamlit as st


API_URL = "http://127.0.0.1:8000"
BACKEND_START_COMMAND = (
    ".\\venv\\Scripts\\python.exe -m uvicorn "
    "src.api.main:app --host 127.0.0.1 --port 8000"
)


st.set_page_config(
    page_title="Farmer Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Farmer Advisory Dashboard")

st.caption(
    "Monitoring advisory requests, weather information, "
    "and system activity."
)


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.header("🌦️ Weather")

location = st.sidebar.text_input(
    "Enter Indian city:",
    value="Bengaluru"
)

if st.sidebar.button("Get Weather"):

    try:

        response = requests.get(
            f"{API_URL}/weather",
            params={"location": location},
            timeout=15
        )

        response.raise_for_status()

        weather = response.json()

        st.session_state["weather"] = weather

    except Exception as exc:

        st.sidebar.error(
            f"Weather request failed: {exc}"
        )


# ============================================================
# WEATHER DISPLAY
# ============================================================

weather = st.session_state.get(
    "weather"
)

if weather:

    st.subheader("🌦️ Current Weather")

    w1, w2, w3, w4 = st.columns(4)

    with w1:
        st.metric(
            "Location",
            weather["location"]
        )

    with w2:
        st.metric(
            "Temperature",
            f'{weather["temperature_c"]} °C'
        )

    with w3:
        st.metric(
            "Humidity",
            f'{weather["humidity_percent"]}%'
        )

    with w4:
        st.metric(
            "Rain",
            f'{weather["rain_mm"]} mm'
        )

    st.caption(
        f'State: {weather.get("state", "N/A")} | '
        f'Time: {weather["weather_time"]}'
    )

st.markdown("---")


# ============================================================
# LOAD ADVISORY HISTORY
# ============================================================

try:

    response = requests.get(
        f"{API_URL}/history",
        params={"limit": 100},
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    records = data.get(
        "records",
        []
    )

except requests.exceptions.ConnectionError as exc:

    st.error(
        "Could not connect to the FastAPI backend. "
        "Start the backend from the project root in a second terminal:"
    )

    st.code(BACKEND_START_COMMAND, language="powershell")
    st.caption("Keep that terminal open, then reload this dashboard.")
    st.exception(exc)

    st.stop()

except requests.exceptions.RequestException as exc:

    st.error(
        "The FastAPI backend responded with a request error."
    )

    st.exception(exc)

    st.stop()


# ============================================================
# NO DATA
# ============================================================

if not records:

    st.info(
        "No advisory requests recorded yet. "
        "Submit a few farmer queries first."
    )

    st.stop()


# ============================================================
# DATAFRAME
# ============================================================

df = pd.DataFrame(records)


# ============================================================
# SUMMARY METRICS
# ============================================================

total_queries = len(df)

average_confidence = (
    pd.to_numeric(
        df["confidence"],
        errors="coerce"
    ).mean()
)
confidence_display = (
    f"{average_confidence:.1%}"
    if pd.notna(average_confidence)
    else "N/A"
)

most_common_intent = (
    df["intent"]
    .value_counts()
    .idxmax()
)


m1, m2, m3 = st.columns(3)

with m1:
    st.metric(
        "Total Queries",
        total_queries
    )

with m2:
    st.metric(
        "Average Confidence",
        confidence_display
    )

with m3:
    st.metric(
        "Most Common Intent",
        most_common_intent
    )


st.markdown("---")


# ============================================================
# INTENT DISTRIBUTION
# ============================================================

st.subheader("📈 Query Intent Distribution")

intent_counts = (
    df["intent"]
    .value_counts()
)

st.bar_chart(
    intent_counts
)


# ============================================================
# RECENT QUERIES
# ============================================================

st.subheader("🕒 Recent Farmer Queries")

display_columns = [
    "query",
    "intent",
    "confidence",
    "timestamp"
]

display_columns = [
    column
    for column in display_columns
    if column in df.columns
]

recent_queries = df[
    display_columns
].head(20)

st.dataframe(
    recent_queries,
    use_container_width=True,
    hide_index=True
)


# ============================================================
# RECENT ADVISORIES
# ============================================================

st.subheader("🌱 Recent Advisories")

advisory_columns = [
    "query",
    "advisory"
]

advisory_columns = [
    column
    for column in advisory_columns
    if column in df.columns
]

st.dataframe(
    df[advisory_columns].head(10),
    use_container_width=True,
    hide_index=True
)