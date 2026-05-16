import pandas as pd
import streamlit as st
import requests

# 1. Configure the page to look modern and premium
st.set_page_config(page_title="H2O Flow", page_icon="💧", layout="centered")

# 2. Inject Custom CSS for Premium Glassmorphism and Gradients
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }
    h1 {
        background: -webkit-linear-gradient(#4facfe, #00f2fe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        font-family: 'Inter', sans-serif;
        font-size: 3.5rem !important;
        margin-bottom: 0px !important;
        padding-bottom: 10px;
    }
    .subtitle {
        text-align: center;
        color: #888;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .stButton>button {
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
        width: 100%;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(79, 172, 254, 0.4);
    }
    .card {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        border: 1px solid rgba(255,255,255,0.05);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# 3. Header Section
st.markdown("<h1>💧 H2O Flow</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Smart AI-Powered Hydration Tracking</p>", unsafe_allow_html=True)

# Your FastAPI backend URL
API_URL = "http://127.0.0.1:8000"

# 4. Create Interactive Tabs
tab1, tab2 = st.tabs(["📝 Log Intake", "📊 View User History"])

# --- TAB 1: LOG INTAKE ---
with tab1:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Add New Intake")
    
    # Using a form to group inputs together before submitting
    with st.form("log_form"):
        user_id = st.text_input("User ID", placeholder="e.g. my_username")
        user_email = st.text_input("User Email", placeholder="e.g. my_email@email.com")
        intake_ml = st.number_input("Amount Consumed (ml)", min_value=10, max_value=5000, value=250, step=50)
        
        # New fields for the Agent's tool!
        col1, col2 = st.columns(2)
        with col1:
            weight = st.number_input("Your Weight (kg)", min_value=20, max_value=200, value=70)
        with col2:
            exercise = st.number_input("Exercise Today (mins)", min_value=0, max_value=300, value=30)
            
        submitted = st.form_submit_button("💧 Log Water Intake")
        
        if submitted:
            if not user_id.strip():
                st.error("⚠️ Please enter a valid User ID.")
            else:
                with st.spinner("Analyzing and logging with AI..."):
                    try:
                        # Make the POST request to your FastAPI /log-intake endpoint
                        response = requests.post(f"{API_URL}/log-intake", json={
                            "user_id": user_id,
                            "user_email": user_email,
                            "intake_ml": intake_ml,
                            "weight_kg": weight,
                            "exercise_mins": exercise
                        })
                        if response.status_code == 200:
                            data = response.json()
                            st.success("✅ " + data.get("message", "Logged successfully!"))
                            # Display the AI feedback coming from your API
                            st.info("🤖 **AI Feedback:** " + data.get("feedback", ""))
                        else:
                            st.error(f"Error {response.status_code}: Failed to log intake.")
                    except Exception as e:
                        st.error(f"Could not connect to the API. Make sure FastAPI is running. Error: {e}")
    st.markdown("</div>", unsafe_allow_html=True)


# --- TAB 2: VIEW HISTORY ---
with tab2:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Check User History")
    
    search_user_id = st.text_input("Enter User ID to search", placeholder="e.g. my_username", key="search_user")
    
    if st.button("📊 Fetch History"):
        if not search_user_id.strip():
            st.warning("⚠️ Please enter a User ID.")
        else:
            with st.spinner("Fetching data..."):
                try:
                    # Make the GET request to your FastAPI /history endpoint
                    response = requests.get(f"{API_URL}/history/{search_user_id}")
                    if response.status_code == 200:
                        history_data = response.json()
                        if history_data:
                            # Convert the JSON array to a Pandas DataFrame for a beautiful table
                            df = pd.DataFrame(history_data)
                            
                            # Clean up the display columns
                            if 'id' in df.columns:
                                df = df.drop(columns=['id']) # Hide database ID
                                
                            st.dataframe(df, use_container_width=True, hide_index=True)
                            
                            # Show a quick summary metric
                            total_water = df['intake_ml'].sum()
                            st.metric(label="Total Water Logged All-Time", value=f"{total_water} ml")
                        else:
                            st.info("📭 No history found for this user.")
                    else:
                        st.error(f"Error {response.status_code}: Failed to fetch history.")
                except Exception as e:
                    st.error(f"Could not connect to the API. Make sure FastAPI is running. Error: {e}")
    st.markdown("</div>", unsafe_allow_html=True)
