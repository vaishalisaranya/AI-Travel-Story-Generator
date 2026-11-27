import os
from datetime import date
from dotenv import load_dotenv
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

from services.gemini_service import travel_plan, travel_story, travel_diary, chat_answer
from services.weather_service import geocode, get_weather, weather_label
from services.maps_service import make_map
from services.image_service import get_destination_photo
from services.budget_service import estimate_budget
from utils.helpers import save_history
from utils.styles import apply_styles

load_dotenv()
if "GEMINI_API_KEY" not in os.environ:
    try:
        os.environ["GEMINI_API_KEY"] = st.secrets.get("GEMINI_API_KEY", "")
        os.environ["UNSPLASH_ACCESS_KEY"] = st.secrets.get("UNSPLASH_ACCESS_KEY", "")
    except Exception:
        pass

st.set_page_config(page_title="AI Travel Story Generator", page_icon="✈️", layout="wide")
apply_styles()

CATEGORIES = ["Adventure", "Historical", "Cultural", "Romantic", "Family Vacation",
              "Beach Vacation", "Nature Exploration", "Spiritual Tourism", "Food Exploration"]
SEASONS = ["Any season", "Spring", "Summer", "Monsoon", "Autumn", "Winter"]
ACCOMMODATION = ["Any", "Budget hotel/hostel", "Mid-range hotel", "Luxury hotel", "Homestay", "Resort"]
TRANSPORT = ["Any", "Public transport", "Train", "Bus", "Car", "Flight", "Walking/cycling"]

def init_state():
    defaults = {"destination": None, "weather": None, "inputs": None, "itinerary": "",
                "story": "", "diary": "", "chat": []}
    for key, value in defaults.items():
        if key not in st.session_state: st.session_state[key] = value
init_state()

with st.sidebar:
    st.markdown("## ✈️ StoryVoyage")
    st.caption("Don't Just Travel, Experience Every Story.")
    page = st.radio("Navigate", ["Home", "Explore Destinations", "Interactive Map",
        "Weather Dashboard", "Budget Planner", "AI Travel Itinerary",
        "Travel Story Generator", "My Travel Diary"], label_visibility="collapsed")
    st.divider()
    st.caption("Powered by Gemini · Open-Meteo · OpenStreetMap")

def header():
    st.markdown("""<div class="hero">
    <div class="eyebrow">Your next chapter begins here</div>
    <h1>AI Travel<br>Story Generator</h1>
    <p>Don't Just Travel, Experience Every Story.</p>
    <p>Discover places, plan thoughtfully, and turn every journey into a story.</p>
    </div>""", unsafe_allow_html=True)

def current_inputs():
    return st.session_state.inputs or {}

def require_trip():
    if not st.session_state.inputs:
        st.info("Start by entering your trip details on the Home page.")
        return False
    return True

def trip_form():
    with st.form("trip_form"):
        left, right = st.columns(2)
        with left:
            start = st.text_input("Starting location", placeholder="e.g. Coimbatore, India")
            destination = st.text_input("Destination / domain", placeholder="e.g. Kyoto, Japan")
            travellers = st.number_input("Number of travellers", 1, 30, 2)
            days = st.number_input("Travel days", 1, 60, 3)
        with right:
            budget = st.number_input("Total budget (INR)", min_value=1.0, value=25000.0, step=1000.0)
            category = st.selectbox("Travel category", CATEGORIES)
            season = st.selectbox("Preferred season", SEASONS)
            accommodation = st.selectbox("Accommodation", ACCOMMODATION)
            transport = st.selectbox("Transportation", TRANSPORT)
        submitted = st.form_submit_button("EXPLORE MY DESTINATION ✈️", use_container_width=True)
    if submitted:
        if not destination.strip():
            st.error("Please enter a destination.")
            return
        if not start.strip():
            st.error("Please enter your starting location.")
            return
        payload = {"start": start.strip(), "destination": destination.strip(),
                   "travellers": int(travellers), "days": int(days), "budget_inr": float(budget),
                   "category": category, "season": season, "accommodation": accommodation,
                   "transport": transport}
        with st.spinner("Finding your destination and checking the forecast…"):
            try:
                loc = geocode(payload["destination"])
                weather = get_weather(loc["lat"], loc["lon"])
            except Exception as exc:
                loc, weather = None, None
                st.warning(f"Location or weather service unavailable: {exc}. You can still use planning features.")
        st.session_state.inputs = payload
        st.session_state.destination = loc
        st.session_state.weather = weather
        st.session_state.itinerary = st.session_state.story = st.session_state.diary = ""
        st.session_state.chat = []
        st.success("Trip saved. Explore the sections from the sidebar.")

if page == "Home":
    header()
    st.write("")
    st.subheader("Build your next adventure")
    trip_form()
    st.markdown("### Made for curious travellers")
    c1,c2,c3 = st.columns(3)
    with c1: st.markdown('<div class="glass"><h3>🧭 Explore</h3><p>Discover landmarks, local experiences, and hidden gems.</p></div>', unsafe_allow_html=True)
    with c2: st.markdown('<div class="glass"><h3>🌦️ Plan smarter</h3><p>Use forecast data and an estimated budget to shape your days.</p></div>', unsafe_allow_html=True)
    with c3: st.markdown('<div class="glass"><h3>📖 Remember</h3><p>Generate an editable travel story and memory book.</p></div>', unsafe_allow_html=True)

elif page == "Explore Destinations":
    st.title("Explore Destinations")
    if require_trip():
        inp = current_inputs()
        st.subheader(inp["destination"])
        photo = get_destination_photo(inp["destination"])
        if photo: st.image(photo, use_container_width=True)
        else: st.info("Add an Unsplash access key to show destination photography. You can still explore your trip.")
        st.write(f"**Travel style:** {inp['category']} · **Season:** {inp['season']} · **Travellers:** {inp['travellers']}")
        if st.button("Generate destination guide", type="primary"):
            with st.spinner("Curating your guide with Gemini…"):
                try: st.session_state.itinerary = travel_plan(inp, st.session_state.weather)
                except Exception as e: st.error(str(e))
        if st.session_state.itinerary: st.markdown(st.session_state.itinerary)

elif page == "Interactive Map":
    st.title("Interactive Map")
    if require_trip():
        loc = st.session_state.destination
        if loc:
            st.caption("Map data uses OpenStreetMap. Zoom and pan to explore the destination.")
            st_folium(make_map(loc), use_container_width=True, height=520, returned_objects=[])
        else:
            st.warning("A map is unavailable because the destination could not be geocoded. Re-enter a more specific city/country on Home.")

elif page == "Weather Dashboard":
    st.title("Weather Dashboard")
    if require_trip():
        weather = st.session_state.weather
        if not weather:
            st.warning("Weather data is unavailable right now.")
        else:
            cur = weather.get("current", {})
            cols = st.columns(4)
            vals = [("🌡️ Temperature", f"{cur.get('temperature_2m','—')} °C"),
                    ("💧 Humidity", f"{cur.get('relative_humidity_2m','—')}%"),
                    ("💨 Wind", f"{cur.get('wind_speed_10m','—')} km/h"),
                    ("🌤️ Feels like", f"{cur.get('apparent_temperature','—')} °C")]
            for col,(label,val) in zip(cols,vals): col.metric(label,val)
            code = cur.get("weather_code")
            st.info(f"Current conditions: {weather_label(int(code)) if code is not None else 'Unavailable'}")
            daily = weather.get("daily", {})
            if daily.get("time"):
                df = pd.DataFrame({"Date":daily["time"], "Max °C":daily["temperature_2m_max"],
                                   "Min °C":daily["temperature_2m_min"]})
                st.dataframe(df, use_container_width=True, hide_index=True)
            if st.button("Get weather-aware activity tips"):
                rain_codes = {51,53,55,56,57,61,63,65,66,67,80,81,82,95,96,99}
                tip = "Choose museums, covered markets, and indoor cultural experiences; keep a flexible plan." if code in rain_codes else "Prioritize outdoor sightseeing earlier or later in the day and keep water/rest breaks."
                st.success(tip)

elif page == "Budget Planner":
    st.title("Budget Planner")
    if require_trip():
        inp = current_inputs()
        estimate = estimate_budget(inp["budget_inr"], inp["travellers"], inp["days"], inp["category"])
        a,b,c = st.columns(3)
        a.metric("Estimated total", f"₹{estimate['total']:,.0f}")
        b.metric("Per person", f"₹{estimate['per_person']:,.0f}")
        c.metric("Per day", f"₹{estimate['per_day']:,.0f}")
        df = pd.DataFrame({"Category":list(estimate["breakdown"].keys()),"Amount (INR)":list(estimate["breakdown"].values())})
        st.plotly_chart(px.pie(df, names="Category", values="Amount (INR)", hole=.45, title="Estimated expense split"), use_container_width=True)
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.caption("Planning estimate only—not live booking prices. Actual costs vary by dates, location, exchange rates, and choices.")
        st.write("**Ways to reduce costs:** travel off-peak, compare public transport, book refundable stays early, and reserve a small contingency.")

elif page == "AI Travel Itinerary":
    st.title("AI Travel Itinerary")
    if require_trip():
        if st.button("Generate / refresh itinerary", type="primary"):
            with st.spinner("Building a personalized itinerary…"):
                try: st.session_state.itinerary = travel_plan(current_inputs(), st.session_state.weather)
                except Exception as e: st.error(str(e))
        if st.session_state.itinerary:
            st.markdown(st.session_state.itinerary)
            st.download_button("Download itinerary (.txt)", st.session_state.itinerary, file_name="travel_itinerary.txt")

elif page == "Travel Story Generator":
    st.title("Travel Story Generator")
    if require_trip():
        if st.button("Write my travel story", type="primary"):
            with st.spinner("Writing your story…"):
                try: st.session_state.story = travel_story(current_inputs())
                except Exception as e: st.error(str(e))
        if st.session_state.story:
            st.markdown(st.session_state.story)
            st.download_button("Download story (.txt)", st.session_state.story, file_name="travel_story.txt")

elif page == "My Travel Diary":
    st.title("📖 My Travel Memory Book")
    if require_trip():
        if st.button("Generate diary draft", type="primary"):
            with st.spinner("Creating your memory book…"):
                try: st.session_state.diary = travel_diary(current_inputs(), st.session_state.itinerary)
                except Exception as e: st.error(str(e))
        if st.session_state.diary:
            st.session_state.diary = st.text_area("Edit your travel diary", st.session_state.diary, height=360)
            st.download_button("Download diary (.txt)", st.session_state.diary, file_name="my_travel_diary.txt")
            if st.button("Save diary to local travel history"):
                save_history({"saved_on": str(date.today()), "trip": current_inputs(), "diary": st.session_state.diary})
                st.success("Diary saved to data/travel_history.json on this machine.")

# Always-available destination-aware assistant for an active trip.
if st.session_state.inputs:
    with st.expander("💬 Smart Travel Assistant"):
        question = st.text_input("Ask a travel question", key="assistant_question")
        if st.button("Ask assistant"):
            if question.strip():
                with st.spinner("Thinking…"):
                    try:
                        answer = chat_answer(st.session_state.inputs["destination"], question.strip())
                        st.session_state.chat.append((question.strip(), answer))
                    except Exception as e: st.error(str(e))
        for q,a in st.session_state.chat:
            st.markdown(f"**You:** {q}\n\n**Assistant:** {a}")
