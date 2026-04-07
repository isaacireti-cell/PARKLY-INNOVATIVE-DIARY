import streamlit as st
import json
import os
import uuid
from datetime import date

FILE_NAME = "mood.json"

# -----------------------------
# Data functions
# -----------------------------
def load_data():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                if isinstance(data, list):
                    return data
            except json.JSONDecodeError:
                pass
    return []

def save_data(data):
    with open(FILE_NAME, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def generate_id():
    return str(uuid.uuid4())[:8]

def get_mood_entries(data):
    return [entry for entry in data if entry.get("type") == "mood"]

def get_diary_entries(data):
    return [entry for entry in data if entry.get("type") == "diary"]

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(
    page_title="Emo Palette - Parkly Innovative Diary",
    page_icon="🌸",
    layout="wide"
)

# -----------------------------
# Custom styling
# -----------------------------
st.markdown("""
    <style>
        .main {
            background-color: #fff8fb;
        }
        .stApp {
            background: linear-gradient(180deg, #fff8fb 0%, #fff0f5 100%);
        }
        h1, h2, h3 {
            color: #7a4f65;
        }
        .stButton > button {
            background-color: #e8cfcf;
            color: #4f3b44;
            border-radius: 8px;
            border: none;
            font-weight: bold;
        }
    </style>
""", unsafe_allow_html=True)

# -----------------------------
# Load data
# -----------------------------
data = load_data()

# -----------------------------
# Header
# -----------------------------
st.title("🌸 Emo Palette - Parkly Innovative Diary")
st.markdown("*“If you get tired, learn to rest, not quit.”*")
st.write("Offline-style prototype built in Python with JSON local storage.")

# -----------------------------
# Sidebar navigation
# -----------------------------
section = st.sidebar.radio(
    "Choose a feature",
    [
        "Record Your Mood",
        "Your Mood Log",
        "Mood Makeover",
        "Mood CleanUp",
        "Diary Book"
    ]
)

# -----------------------------
# 1. Record Mood
# -----------------------------
if section == "Record Your Mood":
    st.header("⛅ Record Your Mood")
    with st.form("record_mood_form"):
        entry_date = st.date_input("Date", value=date.today())
        mood_value = st.text_input("Mood")
        habit_value = st.text_input("Habit")
        note_value = st.text_area("Short Note (optional)")
        submitted = st.form_submit_button("Save Mood Entry")

        if submitted:
            if not mood_value.strip():
                st.warning("Please enter your mood.")
            elif not habit_value.strip():
                st.warning("Please enter your habit.")
            else:
                new_entry = {
                    "id": generate_id(),
                    "type": "mood",
                    "date": str(entry_date),
                    "mood": mood_value.strip(),
                    "habit": habit_value.strip(),
                    "note": note_value.strip()
                }
                data.append(new_entry)
                save_data(data)
                st.success("Mood entry saved successfully!")

# -----------------------------
# 2. View Mood Log
# -----------------------------
elif section == "Your Mood Log":
    st.header("📋 Your Mood Log")
    mood_entries = get_mood_entries(data)

    if mood_entries:
        table_data = []
        for entry in mood_entries:
            table_data.append({
                "ID": entry.get("id", ""),
                "Date": entry.get("date", ""),
                "Mood": entry.get("mood", ""),
                "Habit": entry.get("habit", ""),
                "Note": entry.get("note", "")
            })
        st.dataframe(table_data, use_container_width=True)
    else:
        st.info("No mood entries found yet.")

# -----------------------------
# 3. Update Mood
# -----------------------------
elif section == "Mood Makeover":
    st.header("📝 Mood Makeover")
    mood_entries = get_mood_entries(data)

    if not mood_entries:
        st.info("No mood entries available to update.")
    else:
        options = {
            f"{entry['id']} | {entry['date']} | {entry['mood']}": entry["id"]
            for entry in mood_entries
        }

        selected_label = st.selectbox("Select an entry to update", list(options.keys()))
        selected_id = options[selected_label]

        selected_entry = next((e for e in mood_entries if e["id"] == selected_id), None)

        if selected_entry:
            with st.form("update_form"):
                updated_date = st.date_input(
                    "Update Date",
                    value=date.fromisoformat(selected_entry["date"])
                )
                updated_mood = st.text_input("Update Mood", value=selected_entry.get("mood", ""))
                updated_habit = st.text_input("Update Habit", value=selected_entry.get("habit", ""))
                updated_note = st.text_area("Update Note", value=selected_entry.get("note", ""))
                update_submitted = st.form_submit_button("Update Entry")

                if update_submitted:
                    for entry in data:
                        if entry.get("id") == selected_id and entry.get("type") == "mood":
                            entry["date"] = str(updated_date)
                            entry["mood"] = updated_mood.strip()
                            entry["habit"] = updated_habit.strip()
                            entry["note"] = updated_note.strip()
                            break
                    save_data(data)
                    st.success("Mood entry updated successfully!")

# -----------------------------
# 4. Delete Mood
# -----------------------------
elif section == "Mood CleanUp":
    st.header("🌿 Mood CleanUp")
    mood_entries = get_mood_entries(data)

    if not mood_entries:
        st.info("No mood entries available to delete.")
    else:
        options = {
            f"{entry['id']} | {entry['date']} | {entry['mood']}": entry["id"]
            for entry in mood_entries
        }

        selected_label = st.selectbox("Select an entry to delete", list(options.keys()))
        selected_id = options[selected_label]

        if st.button("Delete Selected Entry"):
            data = [entry for entry in data if not (entry.get("id") == selected_id and entry.get("type") == "mood")]
            save_data(data)
            st.success("Mood entry deleted successfully!")
            st.rerun()

# -----------------------------
# 5. Diary Book
# -----------------------------
elif section == "Diary Book":
    st.header("📖 Diary Book")

    tab1, tab2, tab3 = st.tabs(["Write Entry", "View Past Entries", "Delete Past Entries"])

    with tab1:
        with st.form("diary_form"):
            diary_date = st.date_input("Diary Date", value=date.today(), key="diary_date")
            diary_content = st.text_area("Write your thoughts", height=250)
            diary_submitted = st.form_submit_button("Save Diary Entry")

            if diary_submitted:
                if not diary_content.strip():
                    st.warning("Please write something before saving.")
                else:
                    new_entry = {
                        "id": generate_id(),
                        "type": "diary",
                        "date": str(diary_date),
                        "content": diary_content.strip()
                    }
                    data.append(new_entry)
                    save_data(data)
                    st.success("Diary entry saved successfully!")

    with tab2:
        diary_entries = get_diary_entries(data)
        if diary_entries:
            for entry in diary_entries:
                with st.expander(f"📅 {entry.get('date', '')} | ID: {entry.get('id', '')}"):
                    st.write(entry.get("content", ""))
        else:
            st.info("No diary entries found.")

    with tab3:
        diary_entries = get_diary_entries(data)
        if diary_entries:
            diary_options = {
                f"{entry['id']} | {entry['date']}": entry["id"]
                for entry in diary_entries
            }
            selected_diary_label = st.selectbox("Select a diary entry to delete", list(diary_options.keys()))
            selected_diary_id = diary_options[selected_diary_label]

            if st.button("Delete Selected Diary Entry"):
                data = [entry for entry in data if not (entry.get("id") == selected_diary_id and entry.get("type") == "diary")]
                save_data(data)
                st.success("Diary entry deleted successfully!")
                st.rerun()
        else:
            st.info("No diary entries available to delete.")

# -----------------------------
# Footer
# -----------------------------
st.markdown("---")
st.caption("Built for Parkly Innovative Diary • Python • Streamlit • JSON local storage")