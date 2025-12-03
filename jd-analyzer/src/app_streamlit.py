import streamlit as st
import plotly.express as px
import pandas as pd
from analyzer import extract_skills_from_jd, compare_with_resume, improvement_suggestions

# Page config
st.set_page_config(page_title="AI Job Description Analyzer", page_icon="📑", layout="wide")

# Title + top-right settings
col_title, col_settings = st.columns([10, 1], vertical_alignment="center")
with col_title:
    st.title("📑 AI Job Description Analyzer")
with col_settings:
    if hasattr(st, "popover"):
        with st.popover("⚙️"):
            st.markdown(
                """
                ### Customize Skills Database
                - **Add new skills** → edit `src/skills_db.py` → `SKILLS`
                - **Add aliases** → `SKILL_ALIASES` (e.g., `drf → django`)
                - **Adjust weights** → `SKILL_WEIGHTS` to influence Match Score

                💡 Keep the DB updated for best accuracy.
                """
            )
    else:
        with st.expander("⚙️ Customize Skills Database"):
            st.markdown(
                """
                - **Add new skills** → edit `src/skills_db.py` → `SKILLS`
                - **Add aliases** → `SKILL_ALIASES` (e.g., `drf → django`)
                - **Adjust weights** → `SKILL_WEIGHTS` to influence Match Score
                """
            )

st.write("Paste a job description and compare with your skills to get a match score and missing skills.")

# Input form
with st.form("jd_form"):
    jd_text = st.text_area("Job Description (paste here)", height=260, placeholder="Paste the JD here...")
    resume_input = st.text_input("Your skills (comma-separated)", "Python, SQL, Django, HTML, CSS")
    submitted = st.form_submit_button("🔍 Analyze")

if submitted:
    if not jd_text.strip():
        st.warning("⚠️ Please paste a job description.")
    else:
        # Extract & compare
        jd_skills = extract_skills_from_jd(jd_text)          # <-- list of dicts
        user_skills = [s.strip() for s in resume_input.split(",") if s.strip()]
        result = compare_with_resume(jd_skills, user_skills)  # uses the dict list correctly

        # Extracted JD skills (with status)
        st.subheader("🔍 Extracted JD Skills")
        if jd_skills:
            df = pd.DataFrame(jd_skills)  # columns: name, count, weight, category

            matched_set = {m.lower() for m in result["matched"]}
            missing_set = {m.lower() for m in result["missing"]}

            def status(name: str) -> str:
                n = name.lower()
                if n in matched_set:
                    return "✅ Matched"
                if n in missing_set:
                    return "❌ Missing"
                return "—"

            df["status"] = df["name"].apply(status)
            df = df[["name", "category", "count", "weight", "status"]]
            # Sort: show Missing first, then Matched, then others; within that by weight*count
            df["_score"] = df["count"] * df["weight"]
            status_order = {"❌ Missing": 0, "✅ Matched": 1, "—": 2}
            df["_status_order"] = df["status"].map(status_order).fillna(3)
            df = df.sort_values(by=["_status_order", "_score"], ascending=[True, False])
            df = df.drop(columns=["_score", "_status_order"])

            st.dataframe(df, use_container_width=True)
        else:
            st.info("No recognizable skills found; try another JD or expand the skills DB.")

        # Match result + compact pie
        st.subheader("✅ Match Result")
        col1, col2 = st.columns([1, 1])
        with col1:
            st.metric("Match Score (%)", result["match_score"])
            st.write("**Matched Skills:**", ", ".join(result["matched"]) if result["matched"] else "—")
            st.write("**Missing Skills:**", ", ".join(result["missing"]) if result["missing"] else "—")

        with col2:
            sizes = [len(result["matched"]), len(result["missing"])]
            labels = ["Matched Skills", "Missing Skills"]
            fig = px.pie(
                names=labels,
                values=sizes,
                color=labels,
                color_discrete_map={"Matched Skills": "#4CAF50", "Missing Skills": "#F44336"},
                hole=0.3,
            )
            fig.update_traces(textinfo="percent+label", pull=[0.05, 0.05])
            fig.update_layout(
                title="Skills Match Overview",
                title_x=0.25,
                width=300, height=300, margin=dict(l=10, r=10, t=40, b=10)
            )
            st.plotly_chart(fig, use_container_width=False)

        # Suggestions
        if result["missing"]:
            st.subheader("🧭 Improvement Suggestions")
            tips = improvement_suggestions(result["missing"])
            for k, v in tips.items():
                st.write(f"- **{k}**: {v}")
        else:
            st.success("🎉 Great! You have all the required skills!")

        # Download JSON
        st.download_button(
            label="📥 Download Analysis (JSON)",
            file_name="jd_analysis.json",
            mime="application/json",
            data=str({
                "match_score": result["match_score"],
                "matched": result["matched"],
                "missing": result["missing"],
                "required": result["required"],
            }),
        )





