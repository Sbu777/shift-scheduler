import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="Sawmill Shift Scheduler", layout="wide")
st.title("🕒 Sawmill Shift Scheduler - Sbusiso Malambe")
st.write("Schedule workers, track weekly hours, stop overtime & double-booking.")

# --- ADD SHIFT ---
st.header("1. Add Shift")
c1, c2, c3 = st.columns(3)
with c1:
    shift_date = st.date_input("Date", date.today())
    employee = st.text_input("Employee Name", placeholder="e.g. Thabo Nkuna")
    role = st.selectbox("Role", ["Saw Operator", "Offbearer", "Grader", "Forklift Driver", "Maintenance", "Quality Controller"])
with c2:
    machine = st.selectbox("Machine / Area", ["Band Saw 1", "Band Saw 2", "Resaw", "Edger", "Planer", "Yard / Stacking", "Drying Kiln"])
    shift = st.selectbox("Shift", ["Day Shift (06:00 - 14:00)", "Afternoon (14:00 - 22:00)", "Night Shift (22:00 - 06:00)"])
with c3:
    hours = st.number_input("Hours", min_value=1.0, max_value=16.0, value=8.0)
    status = st.selectbox("Status", ["Scheduled", "Present", "Absent", "On Leave"])

if "shifts" not in st.session_state:
    st.session_state.shifts = pd.DataFrame(columns=["Date","Employee","Role","Machine","Shift","Hours","Status"])

if st.button("✅ Add Shift"):
    if not employee:
        st.error("Please enter employee name")
    else:
        # Check double booking
        same_day = st.session_state.shifts[(st.session_state.shifts["Employee"].str.lower() == employee.lower()) & (st.session_state.shifts["Date"] == str(shift_date))]
        if len(same_day) > 0:
            st.error(f"⚠️ {employee} is ALREADY booked on {shift_date}! Double-booking not allowed.")
        else:
            new = pd.DataFrame([{"Date": str(shift_date), "Employee": employee, "Role": role, "Machine": machine, "Shift": shift, "Hours": hours, "Status": status}])
            st.session_state.shifts = pd.concat([st.session_state.shifts, new], ignore_index=True)
            st.success(f"Saved! {employee} - {shift} - {hours}h")

# --- SCHEDULE TABLE ---
st.header("2. Full Schedule")
if len(st.session_state.shifts) > 0:
    st.dataframe(st.session_state.shifts, use_container_width=True)

    st.header("3. Hours Summary - Who is Overworked?")
    summary = st.session_state.shifts[st.session_state.shifts["Status"] != "Absent"].groupby("Employee")["Hours"].sum().reset_index().sort_values("Hours", ascending=False)
    summary["Overtime?"] = summary["Hours"].apply(lambda x: "🔴 OVERTIME >40h" if x > 40 else "🟢 OK" if x <= 40 else "🟡 Near limit")
    st.dataframe(summary, use_container_width=True)

    # Metrics
    total_shifts = len(st.session_state.shifts)
    total_hours = st.session_state.shifts["Hours"].sum()
    total_workers = st.session_state.shifts["Employee"].nunique()
    k1, k2, k3 = st.columns(3)
    k1.metric("Total Shifts", total_shifts)
    k2.metric("Total Workers", total_workers)
    k3.metric("Total Hours Scheduled", f"{total_hours:.1f}h")

    # Chart
    import plotly.express as px
    fig = px.bar(summary, x="Employee", y="Hours", color="Hours", title="Total Hours per Employee")
    st.plotly_chart(fig, use_container_width=True)

    csv = st.session_state.shifts.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Download Schedule as CSV", csv, "schedule.csv", "text/csv")
else:
    st.info("No shifts yet. Add one above.")

st.caption("Built by Sbusiso Malambe | BSc Forestry & Wood Science | Python + Streamlit")
