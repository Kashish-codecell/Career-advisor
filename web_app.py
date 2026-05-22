import streamlit as st
import pymupdf
from google import genai

# --- 1. PAGE SETUP ---
st.set_page_config(page_title="AI Career Pro", page_icon="🚀", layout="wide")

st.title("🤖 AI Career Advisor & Matcher")
st.markdown("### General Growth Roadmap + Specific Job Matching")

# --- 2. SIDEBAR ---
with st.sidebar:
    st.header("🔑 Setup")
    api_key = st.text_input("Enter Gemini API Key", type="password")
    st.markdown("---")
    st.info("Upload your resume once to get both a general roadmap and a job-specific analysis.")

# --- 3. HELPER FUNCTIONS ---
def get_resume_text(file):
    doc = pymupdf.open(stream=file.read(), filetype="pdf")
    return "".join([page.get_text() for page in doc])

# --- 4. DATA INPUT ---
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📤 1. Upload Resume")
    uploaded_file = st.file_uploader("Upload PDF", type="pdf")

with col2:
    st.subheader("📋 2. Job Description (Optional)")
    job_desc = st.text_area("Paste a specific JD to check your match score:", height=150)

# --- 5. MAIN LOGIC ---
if st.button("🚀 Run Full Analysis"):
    if not api_key or not uploaded_file:
        st.error("Please provide your API Key and upload a Resume!")
    else:
        with st.spinner("Gemini is analyzing your profile..."):
            try:
                client = genai.Client(api_key=api_key)
                resume_text = get_resume_text(uploaded_file)
                
                # --- TASK 1: THE ORIGINAL ROADMAP ---
                roadmap_prompt = f"Act as a Career Expert. Based on this resume, provide a 6-month skill roadmap and top 3 roles: {resume_text}"
                roadmap_res = client.models.generate_content(model="gemini-3.1-flash-lite-preview", contents=roadmap_prompt)
                
                # --- TASK 2: THE JD MATCH (Only if JD is provided) ---
                match_res_text = "Please paste a Job Description in the box above to see your match score."
                if job_desc.strip():
                    match_prompt = f"Compare this Resume: {resume_text} to this JD: {job_desc}. Provide a match % and missing keywords."
                    match_res = client.models.generate_content(model="gemini-3.1-flash-lite-preview", contents=match_prompt)
                    match_res_text = match_res.text

                # Store in session state to display in tabs
                st.session_state['roadmap'] = roadmap_res.text
                st.session_state['match'] = match_res_text
                st.balloons()

            except Exception as e:
                st.error(f"Error: {e}")

# --- 6. DISPLAY RESULTS IN TABS ---
if 'roadmap' in st.session_state:
    st.markdown("---")
    tab1, tab2 = st.tabs(["🗺️ 6-Month Career Roadmap", "🎯 Job Match Analysis"])
    
    with tab1:
        st.markdown(st.session_state['roadmap'])
    
    with tab2:
        st.markdown(st.session_state['match'])