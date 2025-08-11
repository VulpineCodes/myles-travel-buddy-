import os
import streamlit as st
from dotenv import load_dotenv, find_dotenv
from helper.countries_utils import get_country_info
from helper.reddit_utils import get_reddit_comments
from helper.flights_utils import search_flights_google_flights_api
from helper.unsplash_utils import get_unsplash_image
import datetime

# Try to import OpenAI, but don't fail if it's not available
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    st.error("OpenAI package not found. Please install it with: pip install openai")
    OPENAI_AVAILABLE = False
    OpenAI = None

# === Page config ===
st.set_page_config(
    page_title="Myles the Travel Buddy",
    layout="centered",
    initial_sidebar_state="auto",
)

# === Load secrets ===
load_dotenv(find_dotenv())
if os.getenv("REQUESTS_CA_BUNDLE"):
    os.environ["SSL_CERT_FILE"] = os.getenv("REQUESTS_CA_BUNDLE")

# Initialize OpenAI client
if "openai_client" not in st.session_state:
    if OPENAI_AVAILABLE and OpenAI:
        try:
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key and api_key != "placeholder":
                st.session_state.openai_client = OpenAI(api_key=api_key)
            else:
                st.session_state.openai_client = None
        except Exception as e:
            st.warning(f"Could not initialize OpenAI client: {e}")
            st.session_state.openai_client = None
    else:
        st.session_state.openai_client = None

# === Hard-coded guide content for 6 countries ===
GUIDES = {
    "japan": {
        "summary": "A harmonious blend of centuries-old traditions and cutting-edge modernity, Japan invites you to bow before Mt. Fuji, lose yourself in neon-lit streets, and find peace in bamboo groves.",
        "known_for": ["Cherry blossom viewing (hanami)",
                      "High-speed Shinkansen trains",
                      "Meticulous craftsmanship",
                      "Omakase dining"],
        "food_specialties": ["Sushi & sashimi",
                             "Ramen (regional)",
                             "Kaiseki multi-course meals",
                             "Takoyaki"],
        "spots": ["Shibuya Crossing, Tokyo",
                  "Fushimi Inari Shrine, Kyoto",
                  "Historic village of Shirakawa-go",
                  "Arashiyama Bamboo Grove"],
        "distance": "10 200 km",
        "time_diff": "+14 hours",
    },
    "ghana": {
        "summary": "West Africa's golden gateway, Ghana is pulsating with warm hospitality, vibrant markets, sun-kissed beaches, and echoes of its storied past in the castles lining its coast.",
        "known_for": ["Kente cloth weaving",
                      "Colorful Homowo festival",
                      "'Door of No Return' at Cape Coast Castle"],
        "food_specialties": ["Jollof rice",
                             "Banku & tilapia",
                             "Waakye",
                             "Kelewele"],
        "spots": ["Cape Coast Castle",
                  "Kakum National Park canopy walk",
                  "Makola Market, Accra",
                  "Labadi Beach"],
        "distance": "8 100 km",
        "time_diff": "±0 hours",
    },
    "france": {
        "summary": "The world's perennial style icon—France seduces with ornate cathedrals, lavender fields in Provence, Michelin-starred tables, and the undeniable je ne sais quoi of Parisian cafés.",
        "known_for": ["Haute couture",
                      "Fine wines & cheeses",
                      "Eiffel Tower",
                      "Louvre masterpieces"],
        "food_specialties": ["Croissants & baguettes",
                             "Coq au vin",
                             "Bouillabaisse",
                             "Crêpes"],
        "spots": ["Eiffel Tower, Paris",
                  "Palace of Versailles",
                  "Mont Saint-Michel",
                  "Côte d'Azur beaches"],
        "distance": "6 500 km",
        "time_diff": "+6 hours",
    },
    "italy": {
        "summary": "An irresistible patchwork of Roman ruins, Renaissance art, sun-drenched vineyards, and a la dolce vita ethos that pairs perfectly with every gelato cone and espresso shot.",
        "known_for": ["Colosseum",
                      "Tuscan wine tastings",
                      "Venetian gondolas"],
        "food_specialties": ["Neapolitan pizza",
                             "Pasta alla carbonara",
                             "Risotto Milanese",
                             "Tiramisu"],
        "spots": ["Colosseum & Roman Forum, Rome",
                  "Duomo & Uffizi, Florence",
                  "Canals of Venice",
                  "Amalfi Coast"],
        "distance": "7 000 km",
        "time_diff": "+6 hours",
    },
    "egypt": {
        "summary": "Land of the pharaohs—Egypt dazzles with colossal pyramids, amber-lit desert nights, timeless Nile cruises, and bazaars echoing with centuries of spice-laden trade.",
        "known_for": ["Great Pyramids of Giza",
                      "Luxor's Karnak Temple",
                      "Valley of the Kings"],
        "food_specialties": ["Koshari",
                             "Ful medames",
                             "Molokhia soup",
                             "Ta'ameya (Egyptian falafel)"],
        "spots": ["Giza Plateau & Sphinx",
                  "Luxor's Karnak Temple",
                  "Valley of the Kings",
                  "Nile River cruise"],
        "distance": "9 000 km",
        "time_diff": "+7 hours",
    },
    "india": {
        "summary": "A kaleidoscope of color, spirituality, and flavor—India sweeps you from the majestic Taj Mahal to chaotic bazaars, misty Himalayan peaks, and sun-baked deserts.",
        "known_for": ["Vibrant Holi festivals",
                      "Bollywood",
                      "The spice trail",
                      "Yoga's birthplace in Rishikesh"],
        "food_specialties": ["Butter chicken",
                             "Masala dosa",
                             "Biryani",
                             "Samosas & chaats"],
        "spots": ["Taj Mahal, Agra",
                  "Amber Fort, Jaipur",
                  "Kerala backwaters",
                  "Varanasi ghats"],
        "distance": "12 000 km",
        "time_diff": "+10 ½ hours",
    },
}
GUIDES_LOWER = {k.lower(): v for k, v in GUIDES.items()}

defaults = {
    "step": "input",
    "client": None,
    "messages": [],
    "country_info": {},
    "tab": "chat",
    # form fields
    "input_name": "",
    "input_origin": "",
    "input_location": "",
    "input_destination": "",
    "input_dietary": "No",
    "input_allergies": "",
    "input_gender": "",
    "input_sexuality": "",
    "input_religion": "",
    "input_race": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if st.session_state.client is None:
    st.session_state.client = st.session_state.openai_client

def submit_form():
    st.session_state.name              = st.session_state.input_name.strip()
    st.session_state.origin            = st.session_state.input_origin.strip()
    st.session_state.current_location  = st.session_state.input_location.strip()
    st.session_state.destination       = st.session_state.input_destination.strip()
    if st.session_state.input_dietary == "Yes":
        st.session_state.dietary_restrictions = st.session_state.input_allergies.strip()
    else:
        st.session_state.dietary_restrictions = None
    st.session_state.gender    = st.session_state.input_gender or None
    st.session_state.sexuality = st.session_state.input_sexuality or None
    st.session_state.religion  = st.session_state.input_religion or None
    st.session_state.race      = st.session_state.input_race or None
    st.session_state.step      = "output"

# --- STEP 1: INPUT FORM ---
if st.session_state.step == "input":
    st.image(
        "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=800",
        use_container_width=True,
    )
    st.title("👋 Hi, I'm Myles, your Travel Buddy")
    st.write("Fill in these details to get started on your personalized travel guide:")

    with st.form("user_info_form", clear_on_submit=False):
        st.text_input("Your name", key="input_name")
        c1, c2 = st.columns(2)
        with c1:
            st.text_input("Country of origin", key="input_origin")
        with c2:
            st.text_input("Current location", key="input_location")
        st.text_input("Destination country", key="input_destination")
        st.radio("Any dietary restrictions/allergies?", ["No","Yes"], horizontal=True, key="input_dietary")
        if st.session_state.input_dietary == "Yes":
            st.text_area("List your dietary restrictions or allergies", key="input_allergies")
        with st.expander("Optional info (helps tailor suggestions)"):
            st.selectbox("Gender",    ["","Male","Female","Non-binary","Other"], key="input_gender")
            st.selectbox("Sexuality", ["","Heterosexual","Homosexual","Bisexual","Other"], key="input_sexuality")
            st.selectbox("Religion",  ["","Christian","Muslim","Hindu","Jewish","Other"], key="input_religion")
            st.text_input("Race / Ethnicity", key="input_race")
        st.form_submit_button("Create my travel guide", on_click=submit_form)

# --- STEP 2: OUTPUT & CHAT / FLIGHTS ---
else:
    st.sidebar.markdown(f"**👤 {st.session_state.name}**")
    st.sidebar.markdown(f"🌍 From: {st.session_state.origin}")
    st.sidebar.markdown(f"📍 Currently: {st.session_state.current_location}")
    st.sidebar.markdown(f"✈️ To: {st.session_state.destination}")
    if st.session_state.dietary_restrictions:
        st.sidebar.markdown(f"🥗 Dietary: {st.session_state.dietary_restrictions}")

    tab = st.sidebar.radio("Switch view", ["Chat with Local","Find Flights"],
                           index=0 if st.session_state.tab=="chat" else 1)
    st.session_state.tab = "chat" if tab=="Chat with Local" else "flights"

    if st.session_state.tab == "chat":
        st.title(f"✈️ Your Travel Guide: {st.session_state.destination}")

        # fetch country info once
        if not st.session_state.country_info:
            with st.spinner("Retrieving destination details…"):
                info = get_country_info(st.session_state.destination)
                if not info:
                    st.error("Sorry, I couldn't find that country.")
                    st.stop()
                st.session_state.country_info = info
        country = st.session_state.country_info
        code = country["name"].lower()

        col_img, col_metrics = st.columns([2,1])
        with col_img:
            st.subheader(f"{country['name']} {country.get('flag','')}")
            try:
                unsplash_url = get_unsplash_image(country["name"])
                if unsplash_url:
                    st.image(
                        unsplash_url,
                        caption=country["name"],
                        use_container_width=True,
                    )
                else:
                    st.write("*Image unavailable*")
            except Exception:
                st.write("*Image unavailable*")
        with col_metrics:
            st.metric("Capital", country["capital"])
            st.metric("Region",  country["region"])
        st.markdown(f"**Languages:** {country['languages']}")

        guide = GUIDES_LOWER.get(code)

        st.markdown("### 📝 Summary")
        st.write(guide["summary"] if guide else "*(Coming soon — a concise overview!)*")

        st.markdown("### 🌟 What it's known for")
        if guide:
            for x in guide["known_for"]:
                st.write(f"- {x}")
        else:
            st.write("*(Coming soon — highlights!)*")

        st.markdown("### 🍽️ Food specialties")
        if guide:
            for x in guide["food_specialties"]:
                st.write(f"- {x}")
        else:
            st.write("*(Coming soon — dishes!)*")

        st.markdown("### 📸 Popular tourist spots")
        if guide:
            for x in guide["spots"]:
                st.write(f"- {x}")
        else:
            st.write("*(Coming soon — spots!)*")

        st.markdown("### 🌐 Distance & Time Difference")
        dcol, tcol = st.columns(2)
        dcol.metric("Distance",  guide["distance"] if guide else "… km")
        tcol.metric("Time diff", guide["time_diff"] if guide else "… hours")

        # --- NO Initial welcome message! ---

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        prompt = st.chat_input("Ask your virtual local anything!")
        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            if len([m for m in st.session_state.messages if m["role"] == "user"]) == 1:
                # First user message: full intro prompt
                intro = f"""
You are a friendly local from {country['name']} {country.get('flag','')}.
Your name is a common local name. Greet warmly, share one phrase with translation,
one tradition, and one do/don't.
Info:
- Capital: {country['capital']}
- Region: {country['region']}
- Languages: {country['languages']}
"""
                messages = [{"role":"system","content":intro}] + st.session_state.messages
            else:
                messages = [{"role":"system",
                             "content":f"You are a friendly local from {country['name']}."}
                            ] + st.session_state.messages

            response = st.session_state.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                stream=True
            )
            
            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                full_response = ""
                for chunk in response:
                    if chunk.choices[0].delta.content is not None:
                        full_response += chunk.choices[0].delta.content
                        message_placeholder.markdown(full_response + "▌")
                message_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})

    else:
        st.markdown("---")
        st.subheader("✈️ Find Flights")

        dep    = st.text_input("Departure Airport Code (e.g. JFK)")
        arr    = st.text_input("Arrival Airport Code (e.g. LHR)")
        out_dt = st.date_input("Departure Date", datetime.date.today())
        ret_dt = st.date_input("Return Date",    datetime.date.today() + datetime.timedelta(days=7))

        if st.button("Search Flights"):
            if not dep or not arr:
                st.warning("Please enter both departure & arrival codes.")
            else:
                with st.spinner("Searching Google Flights..."):
                    try:
                        flights = search_flights_google_flights_api(
                            dep, arr,
                            out_dt.isoformat(),
                            ret_dt.isoformat()
                        )
                        if not flights:
                            st.info("No flights found.")
                        else:
                            for f in flights[:3]:
                                price = f.get("price","N/A")
                                dur   = f.get("total_duration","N/A")
                                if isinstance(dur,int):
                                    h,m = divmod(dur,60)
                                    dur = f"{h}h {m}m"
                                st.markdown(f"**Price:** ${price} • **Duration:** {dur}")
                                st.markdown("**Segments:**")
                                for seg in f["flights"]:
                                    da, aa = seg["departure_airport"], seg["arrival_airport"]
                                    st.markdown(f"- {da['name']} → {aa['name']}  ({seg['airline']} {seg['flight_number']})")
                                    st.markdown(f"  • Departs: `{da['time']}` • Arrives: `{aa['time']}`")
                                st.markdown("---")
                    except Exception as e:
                        st.error(f"Error fetching flights: {e}") 