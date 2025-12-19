import streamlit as st
import csv
import os
import json
import pandas as pd
from datetime import datetime
st.set_page_config(page_title="My Health App", page_icon="💪", layout="centered")
# --- FILE SETUP ---
PROFILE_FILE = "user_profile.json"
PROGRESS_FILE = "my_progress.csv"

# --- FUNCTIONS ---
def save_profile(name, height, age, gender, activity_level):
    data = {"name": name, "height": height, "age": age, "gender": gender, "activity_level": activity_level}
    with open(PROFILE_FILE, 'w') as f:
        json.dump(data, f)

def load_profile():
    if os.path.exists(PROFILE_FILE):
        with open(PROFILE_FILE, 'r') as f:
            return json.load(f)
    return None

def calculate_bmr(weight, height, age, gender):
    if gender.lower() == 'm':
        return (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        return (10 * weight) + (6.25 * height) - (5 * age) - 161

def save_progress(weight, tdee, goal_cal):
    file_exists = os.path.isfile(PROGRESS_FILE)
    today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Check if file exists to handle headers properly
    with open(PROGRESS_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["Date", "Weight (kg)", "Maintenance Cal", "Target Cal"])
        writer.writerow([today, weight, int(tdee), int(goal_cal)])

# --- THE APP INTERFACE ---
st.title("💪 Health Tracker Pro")

# Load Profile
user_data = load_profile()

# Sidebar for Profile Management
with st.sidebar:
    st.header("User Profile")
    if user_data:
        st.success(f"Welcome back, {user_data['name']}!")
        if st.button("Reset Profile"):
            if os.path.exists(PROFILE_FILE):
                os.remove(PROFILE_FILE)
                st.rerun()
    else:
        st.warning("Please setup your profile.")

# Main App Logic
if not user_data:
    st.header("New User Setup")
    name = st.text_input("Name")
    height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0)
    age = st.number_input("Age", min_value=10, max_value=100, step=1)
    gender = st.radio("Gender", ["M", "F"])
    activity_map = {"Sedentary": 1.2, "Light": 1.375, "Moderate": 1.55, "High": 1.725}
    activity = st.selectbox("Activity Level", list(activity_map.keys()))
    
    if st.button("Create Profile"):
        save_profile(name, height, age, gender, activity)
        st.success("Profile Saved! Refreshing...")
        st.rerun()

else:
    # DAILY TRACKER UI
    st.subheader(f"Today's Entry for {user_data['name']}")
    
    current_weight = st.number_input("Current Weight (kg)", value=0.0, step=0.1)
    
    if st.button("Calculate & Save"):
        if current_weight > 0:
            # Calculation
            activity_map = {"Sedentary": 1.2, "Light": 1.375, "Moderate": 1.55, "High": 1.725}
            factor = activity_map.get(user_data['activity_level'], 1.2)
            bmr = calculate_bmr(current_weight, user_data['height'], user_data['age'], user_data['gender'])
            tdee = bmr * factor
            standard_loss = tdee - 500
            
            # Display Results
            st.divider()
            col1, col2 = st.columns(2)
            col1.metric("Maintenance", f"{int(tdee)} kcal")
            col2.metric("Target (Loss)", f"{int(standard_loss)} kcal", "-500")
            
            # Save
            save_progress(current_weight, tdee, standard_loss)
            st.success("✅ Data Saved!")
        else:
            st.error("Please enter a valid weight.")

    # --- VISUALIZATION (DATA SCIENCE PART) ---
    if os.path.exists(PROGRESS_FILE):
        st.divider()
        st.subheader("📉 Your Progress Chart")
        
        try:
            # Load CSV into Pandas DataFrame
            df = pd.read_csv(PROGRESS_FILE)
            
            # Clean up column names (remove extra spaces just in case)
            df.columns = [c.strip() for c in df.columns]
            
            # Convert Date to proper datetime object
            df['Date'] = pd.to_datetime(df['Date'])
            
            # Plot Line Chart
            st.line_chart(df, x='Date', y='Weight (kg)')
            
            # Show Raw Data Table
            with st.expander("See Raw Data"):
                st.dataframe(df)
                
        except Exception as e:
            st.error(f"Error loading graph: {e}")

