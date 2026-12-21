import os
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="ProCV Builder",
    page_icon="📄",
    layout="centered",
)

st.title("📄 ProCV Builder")
st.caption("Create an industry-focused, ATS-friendly CV in a maximum of two pages.")

# Prefer Streamlit Secrets in deployment; environment variables also work locally.
def get_api_key():
    try:
        return st.secrets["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"]
    except Exception:
        return os.getenv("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", "")

api_key = get_api_key()

with st.form("cv_form"):
    st.subheader("1. Personal information")
    name = st.text_input("Full name *")
    email = st.text_input("Email address *")
    phone = st.text_input("Phone number")
    location = st.text_input("City and country", placeholder="e.g. Karachi, Pakistan")
    linkedin = st.text_input("LinkedIn profile URL (optional)")
    portfolio = st.text_input("Portfolio / GitHub URL (optional)")

    st.subheader("2. Career target")
    industry = st.selectbox(
        "Target industry *",
        [
            "IT & Software",
            "Web Development",
            "Artificial Intelligence",
            "Cybersecurity",
            "Data Science",
            "Business & Management",
            "Marketing",
            "Finance",
            "Healthcare",
            "Education",
            "Engineering",
            "Other",
        ],
    )
    target_role = st.text_input("Target job title *", placeholder="e.g. Junior Python Developer")
    experience_level = st.selectbox(
        "Career level",
        ["Student", "Entry-level / Fresher", "1–3 years", "3–5 years", "5+ years"],
    )
    job_market = st.selectbox(
        "Where are you applying?",
        ["Pakistan", "International", "Both Pakistan and International", "Remote"],
    )

    st.subheader("3. Education and experience")
    summary = st.text_area("Professional summary (optional)", height=90)
    education = st.text_area(
        "Education *",
        height=110,
        placeholder="Qualification, institution, city, dates, grades (if relevant)",
    )
    experience = st.text_area(
        "Work experience",
        height=140,
        placeholder="Role, employer, dates, responsibilities and measurable achievements. "
                    "If you have no work experience, write 'No formal work experience yet'.",
    )

    st.subheader("4. Skills and evidence")
    skills = st.text_area("Technical and professional skills *", height=100)
    projects = st.text_area(
        "Projects (optional)",
        height=120,
        placeholder="Project name, what you built, tools used, and outcome",
    )
    certifications = st.text_area("Certifications and courses (optional)", height=90)
    languages = st.text_input("Languages", placeholder="e.g. English, Urdu")
    achievements = st.text_area("Achievements / volunteering (optional)", height=90)

    submitted = st.form_submit_button("Generate my professional CV", type="primary", use_container_width=True)

if submitted:
    required = {
        "Full name": name,
        "Email address": email,
        "Target job title": target_role,
        "Education": education,
        "Skills": skills,
    }
    missing = [label for label, value in required.items() if not value.strip()]
    if missing:
        st.error("Please complete the required fields: " + ", ".join(missing))
    elif not api_key:
        st.error(
            "Groq API key not found. Add GROQ_API_KEY to Streamlit Secrets "
            "or set it as an environment variable."
        )
    else:
        prompt = f"""
You are an expert professional CV writer and ATS optimization specialist.

Create a truthful, polished, industry-specific CV using only the candidate details below.
Requirements:
- Maximum two pages when exported or printed.
- Use a clean, ATS-friendly structure with standard headings.
- Tailor the professional summary, skills, and wording to the target industry and job title.
- Use concise achievement-focused bullet points where supported by the facts.
- Include relevant keywords naturally, without keyword stuffing.
- Do not invent employers, dates, degrees, grades, certifications, skills, achievements,
  metrics, or responsibilities.
- If information is missing, omit it rather than guessing.
- If the candidate is a student or fresher, emphasize education, projects, skills,
  coursework, volunteering, and transferable strengths without pretending they have
  professional experience.
- Do not include a photo, date of birth, marital status, national ID, or full street address.
- Return the CV only, in well-formatted Markdown.
- Keep it concise enough for a maximum two-page CV.

CANDIDATE DETAILS
Full name: {name}
Email: {email}
Phone: {phone}
Location: {location}
LinkedIn: {linkedin}
Portfolio/GitHub: {portfolio}
Target industry: {industry}
Target job title: {target_role}
Career level: {experience_level}
Job market: {job_market}
Professional summary supplied by candidate: {summary}
Education: {education}
Work experience: {experience}
Skills: {skills}
Projects: {projects}
Certifications/courses: {certifications}
Languages: {languages}
Achievements/volunteering: {achievements}
"""
        try:
            with st.spinner("Building your tailored CV..."):
                client = Groq(api_key=api_key)
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {
                            "role": "system",
                            "content": "You write accurate, concise, professional, ATS-friendly CVs.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.35,
                    max_completion_tokens=3500,
                )
                cv_markdown = response.choices[0].message.content.strip()

            st.session_state["generated_cv"] = cv_markdown
            st.success("Your CV is ready.")
        except Exception as exc:
            st.error(f"Could not generate the CV. Please check your API key and try again. Details: {exc}")

if st.session_state.get("generated_cv"):
    st.divider()
    st.subheader("Your professional CV")
    st.markdown(st.session_state["generated_cv"])
    st.download_button(
        "⬇️ Download CV as Markdown",
        data=st.session_state["generated_cv"],
        file_name="professional_cv.md",
        mime="text/markdown",
        use_container_width=True,
    )
    st.caption(
        "Tip: Open the downloaded Markdown in a document editor and export it as PDF. "
        "Check all dates, contact details, and claims before sending."
    )

st.divider()
st.caption("Your information is sent to Groq to generate the CV. Avoid entering sensitive information such as passwords or national ID numbers.")
