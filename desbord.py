
import streamlit as st
import json
from pathlib import Path
from datetime import date, timedelta


# ==============================
# PAGE CONFIGURATION
# ==============================

st.set_page_config(
    page_title="Habit Tracker",
    page_icon="🎯",
    layout="wide"
)

DATA_FILE = Path(__file__).parent / "habits.json"


# ==============================
# CUSTOM CSS
# ==============================

st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .habit-card {
        background-color: #1c2333;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #30394d;
        margin-bottom: 12px;
    }

    .small-text {
        color: #aab4c5;
        font-size: 14px;
    }

    h1 {
        color: #60a5fa;
    }
</style>
""", unsafe_allow_html=True)


# ==============================
# DATA MANAGEMENT
# ==============================

def load_data():

    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r") as file:
                data = json.load(file)

            if isinstance(data, list):
                return data

        except (json.JSONDecodeError, OSError):
            st.error("Unable to read habits.json.")

    return []


def save_data():

    with open(DATA_FILE, "w") as file:
        json.dump(st.session_state.habits, file, indent=4)


if "habits" not in st.session_state:
    st.session_state.habits = load_data()


# ==============================
# HABIT FUNCTIONS
# ==============================

def add_habit(name):

    name = name.strip()

    if not name:
        st.error("Please enter a habit name.")
        return

    for habit in st.session_state.habits:
        if habit["name"].lower() == name.lower():
            st.error("This habit already exists.")
            return

    st.session_state.habits.append({
        "name": name,
        "completed_dates": []
    })

    save_data()
    st.success("Habit added successfully!")


def complete_habit(index):

    today = date.today().isoformat()

    habit = st.session_state.habits[index]

    if today in habit["completed_dates"]:
        st.warning("Already completed today!")
    else:
        habit["completed_dates"].append(today)
        save_data()
        st.success("Habit completed!")


def delete_habit(index):

    st.session_state.habits.pop(index)
    save_data()
    st.success("Habit deleted successfully!")


def update_habit(index, new_name):

    new_name = new_name.strip()

    if not new_name:
        st.error("Habit name cannot be empty.")
        return

    for i, habit in enumerate(st.session_state.habits):
        if i != index and habit["name"].lower() == new_name.lower():
            st.error("This habit already exists.")
            return

    st.session_state.habits[index]["name"] = new_name

    save_data()
    st.success("Habit updated successfully!")


# ==============================
# STATISTICS FUNCTIONS
# ==============================

def calculate_streak(habit):

    completed = set(habit["completed_dates"])
    today = date.today()

    if today.isoformat() in completed:
        current_day = today

    elif (today - timedelta(days=1)).isoformat() in completed:
        current_day = today - timedelta(days=1)

    else:
        return 0

    streak = 0

    while current_day.isoformat() in completed:
        streak += 1
        current_day -= timedelta(days=1)

    return streak


def weekly_stats():

    today = date.today()
    week_start = today - timedelta(days=6)

    total_possible = len(st.session_state.habits) * 7
    total_completed = 0

    stats = []

    for habit in st.session_state.habits:

        completed = set(habit["completed_dates"])

        count = 0

        for day in range(7):
            check_date = week_start + timedelta(days=day)

            if check_date.isoformat() in completed:
                count += 1

        total_completed += count

        stats.append({
            "Habit": habit["name"],
            "Completed Days": count,
            "Percentage": round((count / 7) * 100, 2),
            "Streak": calculate_streak(habit)
        })

    percentage = (
        (total_completed / total_possible) * 100
        if total_possible else 0
    )

    return total_completed, total_possible, percentage, stats


# ==============================
# HEADER
# ==============================

st.title("🎯 Habit Tracker")

st.markdown(
    "### Build better habits. Track your progress. Achieve your goals."
)

st.caption(f"Today: {date.today().strftime('%d %B %Y')}")

st.divider()


# ==============================
# DASHBOARD
# ==============================

total_habits = len(st.session_state.habits)

completed_today = sum(
    date.today().isoformat() in habit["completed_dates"]
    for habit in st.session_state.habits
)

today_percentage = (
    completed_today / total_habits * 100
    if total_habits else 0
)

total_completed, total_possible, weekly_percentage, stats = weekly_stats()

col1, col2, col3, col4 = st.columns(4)

col1.metric("📋 Total Habits", total_habits)

col2.metric("✅ Completed Today", completed_today)

col3.metric("📅 Weekly Progress", f"{weekly_percentage:.1f}%")

col4.metric("🔥 Daily Completion", f"{today_percentage:.1f}%")

st.progress(today_percentage / 100)

st.divider()


# ==============================
# SIDEBAR
# ==============================

st.sidebar.title("🎯 Habit Tracker")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Habit",
        "Manage Habits",
        "Weekly Statistics"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Stay consistent. Small steps create big results!"
)


# ==============================
# DASHBOARD PAGE
# ==============================

if page == "Dashboard":

    st.header("🏠 My Dashboard")

    st.subheader("Today's Habits")

    if not st.session_state.habits:

        st.info("No habits added yet. Start by adding your first habit!")

    else:

        for index, habit in enumerate(st.session_state.habits):

            done = date.today().isoformat() in habit["completed_dates"]

            with st.container(border=True):

                col1, col2, col3 = st.columns([4, 2, 2])

                col1.markdown(f"**{habit['name']}**")

                if done:
                    col2.success("Completed")
                else:
                    col2.warning("Pending")

                if not done:
                    if col3.button(
                        "Mark Complete",
                        key=f"complete_{index}",
                        use_container_width=True
                    ):
                        complete_habit(index)
                        st.rerun()


# ==============================
# ADD HABIT PAGE
# ==============================

elif page == "Add Habit":

    st.header("➕ Add New Habit")

    with st.form("add_habit_form"):

        habit_name = st.text_input(
            "Habit Name",
            placeholder="Example: Reading, Exercise, Python Practice"
        )

        submitted = st.form_submit_button(
            "Add Habit",
            use_container_width=True
        )

        if submitted:
            add_habit(habit_name)
            st.rerun()


# ==============================
# MANAGE HABITS PAGE
# ==============================

elif page == "Manage Habits":

    st.header("⚙️ Manage Your Habits")

    if not st.session_state.habits:

        st.info("No habits available.")

    else:

        for index, habit in enumerate(st.session_state.habits):

            with st.container(border=True):

                st.markdown(f"### {habit['name']}")

                col1, col2 = st.columns(2)

                with col1:

                    with st.form(f"edit_form_{index}"):

                        new_name = st.text_input(
                            "Edit habit name",
                            value=habit["name"],
                            key=f"edit_name_{index}"
                        )

                        if st.form_submit_button("Update Habit"):
                            update_habit(index, new_name)
                            st.rerun()

                with col2:

                    if st.button(
                        "🗑️ Delete Habit",
                        key=f"delete_{index}"
                    ):
                        delete_habit(index)
                        st.rerun()


# ==============================
# WEEKLY STATISTICS PAGE
# ==============================

elif page == "Weekly Statistics":

    st.header("📊 Weekly Statistics")

    if not st.session_state.habits:

        st.info("Add habits to see your statistics.")

    else:

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Completed",
            f"{total_completed}/{total_possible}"
        )

        col2.metric(
            "Overall Completion",
            f"{weekly_percentage:.2f}%"
        )

        st.progress(weekly_percentage / 100)

        st.subheader("Habit Performance")

        for item in stats:

            st.markdown(f"**{item['Habit']}**")

            st.progress(item["Percentage"] / 100)

            c1, c2, c3 = st.columns(3)

            c1.write(f"Completed: {item['Completed Days']}/7")

            c2.write(f"Progress: {item['Percentage']}%")

            c3.write(f"🔥 Streak: {item['Streak']} days")

            st.divider()

        st.subheader("📈 Weekly Completion Chart")

        chart_data = {
            "Habit": [item["Habit"] for item in stats],
            "Completed Days": [
                item["Completed Days"] for item in stats
            ]
        }

        st.bar_chart(
            chart_data,
            x="Habit",
            y="Completed Days"
        )


# ==============================
# FOOTER
# ==============================

st.divider()

st.caption("Habit Tracker | Built with Python and Streamlit")
