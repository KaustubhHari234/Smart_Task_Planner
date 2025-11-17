# streamlit_app.py
import os
import streamlit as st
import requests

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")

st.set_page_config(page_title="Smart Task Planner", layout="centered")

st.title("Smart Task Planner")
st.caption("Enter a goal, let an LLM break it down into tasks. Choose mode: conservative, balanced, or creative.")

with st.form("goal_form"):
    title = st.text_input("Goal title", value="Launch MVP in 2 weeks")
    description = st.text_area("Description (optional)", value="")
    target_date = st.text_input("Target date (YYYY-MM-DD) (optional)", value="")
    mode = st.selectbox("Mode", options=["conservative", "balanced", "creative"], index=0)
    model = st.text_input("LLM model (optional)", value="")
    save = st.checkbox("Save plan to DB (requires MONGO_URI)", value=False)
    submitted = st.form_submit_button("Generate Plan")
    
if submitted:
    payload = {"title": title, "description": description, "target_date": target_date}
    params = {"save": str(save).lower(), "mode": mode}
    if model:
        params["model"] = model

    try:
        with st.spinner("Generating plan..."):
            r = requests.post(f"{API_BASE}/generate", json=payload, params=params, timeout=120)
    except requests.RequestException as e:
        st.error(f"Request failed: {e}")
    else:
        if r.status_code != 200:
            st.error(f"Error {r.status_code}: {r.text}")
        else:
            plan = r.json()
            st.success(f"Plan generated ({plan.get('mode', mode)})")
            st.markdown("#### Goal")
            st.write(plan.get("goal"))

            tasks = plan.get("tasks") or []
            if tasks:
                st.markdown("### Tasks")
                for t in tasks:
                    header = f"{t.get('id')} — {t.get('title')}"
                    dates = f"{t.get('start_date')} → {t.get('end_date')}"
                    st.markdown(f"**{header}**  \n{dates}  \nPriority: {t.get('priority', 'medium')}")
                    if t.get("description"):
                        st.write(t.get("description"))
                    if t.get("assignee"):
                        st.write(f"Assignee: {t.get('assignee')}")
                    st.divider()
            else:
                st.info("No tasks returned. Inspect raw LLM output below.")
                st.json(plan.get("raw_llm") or plan)
