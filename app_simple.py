import os
import streamlit as st
from dotenv import load_dotenv, find_dotenv
from helper.countries_utils import get_country_info
from helper.unsplash_utils import get_unsplash_image
import datetime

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
    "country_info": {},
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

# --- STEP 2: OUTPUT ---
else:
    st.sidebar.markdown(f"**👤 {st.session_state.name}**")
    st.sidebar.markdown(f"🌍 From: {st.session_state.origin}")
    st.sidebar.markdown(f"📍 Currently: {st.session_state.current_location}")
    st.sidebar.markdown(f"✈️ To: {st.session_state.destination}")
    if st.session_state.dietary_restrictions:
        st.sidebar.markdown(f"🥗 Dietary: {st.session_state.dietary_restrictions}")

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
                )
            else:
                st.write("*Image unavailable*")
        except Exception as e:
            st.write(f"*Image unavailable: {e}*")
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

    st.info("💬 Chat functionality with AI coming soon! Add your OpenAI API key to enable it.")

    if st.button("🔄 Start Over"):
        st.session_state.step = "input"
        st.rerun() 