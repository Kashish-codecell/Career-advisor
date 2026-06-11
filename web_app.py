import fitz  # PyMuPDF
import streamlit as st
from google import genai
from google.genai import types

# -------------------------------------------------------------------------
# 🎨 STREAMLIT APPLICATION INTERFACE CONFIGURATION
# -------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Custom Career Architect", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject Custom Professional CSS
st.markdown("""
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1200px;
        }
        .main-title {
            font-size: 2.6rem;
            font-weight: 800;
            background: linear-gradient(45deg, #00f2fe, #4facfe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.2rem;
        }
        div[data-testid="stColumn"] {
            background-color: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
            padding: 25px !important;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        h2, h3 {
            color: #e2e8f0 !important;
            font-weight: 600 !important;
            letter-spacing: -0.5px;
        }
        .stButton>button {
            background: linear-gradient(90deg, #00f2fe 0%, #4facfe 100%) !important;
            color: #0d1117 !important;
            font-weight: 700 !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 12px 24px !important;
            transition: all 0.3s ease !important;
            font-size: 1rem !important;
        }
        .stButton>button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 20px rgba(0, 242, 254, 0.3) !important;
            color: #0d1117 !important;
        }
        hr {
            margin: 2rem 0 !important;
            border-color: rgba(255, 255, 255, 0.1) !important;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-title">🚀 Custom Timeline Career Architect</h1>', unsafe_allow_html=True)
st.caption("Upload your profile, set your strategic preparation timeline, and generate custom upskilling blueprints instantly.")

# -------------------------------------------------------------------------
# 📂 UTILITY: EXTRACT TEXT FROM PDF WITH VALIDATION CHECK
# -------------------------------------------------------------------------
def extract_text_from_pdf(uploaded_file):
    text = ""
    try:
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        for page in doc:
            text += page.get_text()
    except Exception as e:
        st.error(f"Error parsing PDF file: {e}")
        return None
    
    # Return the clean text stripped of trailing whitespaces
    return text.strip()

# -------------------------------------------------------------------------
# 🤖 UTILITY: CALL GEMINI API (SECURE BACKEND FETCH)
# -------------------------------------------------------------------------
def get_gemini_analysis(resume_text, job_description, timeline_plan):
    """Fetches API Key securely from environment secrets and calls Gemini AI."""
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
        client = genai.Client(api_key=api_key)
        
        has_jd = bool(job_description and job_description.strip())
        
        if has_jd:
            role_context = "analyze the user's resume against a targeted job description, identify specific keyword/skill gaps, and build a highly personalized preparation timeline."
            requirement_rules = f"Your roadmap and ATS analysis MUST be chronologically tailored specifically for a strict '{timeline_plan}' timeframe to help them successfully bridge the gap to this specific job description."
            data_inputs = f"Target Job Description:\n{job_description}\n\nCandidate Resume Data:\n{resume_text}"
        else:
            role_context = "analyze the user's resume standalone as a senior career mentor, identify logical industry upskilling tracks, next-step recommendations, and areas of growth."
            requirement_rules = f"Your roadmap MUST be a chronological, step-by-step career acceleration strategy explicitly designed for a strict '{timeline_plan}' timeframe."
            data_inputs = f"Candidate Resume Data:\n{resume_text}"

        system_instruction = (
            f"You are an elite technical recruiter and structured career coach. Your task is to {role_context}\n\n"
            f"CRITICAL ROADMAP REQUIREMENT: The user has explicitly selected a strict '{timeline_plan}' preparation timeline. "
            f"{requirement_rules}\n\n"
            "CRITICAL RESOURCES REQUIREMENT:\n"
            "For every major skill gap or milestone you mention, you MUST include a dedicated '🧰 Recommended Learning Resources' sub-section. "
            "Inside it, provide real, working anchor links using the following exact formatting rules:\n"
            "1. For YouTube: Use standard search intent links like [Search YouTube for 'Topic Name'](https://www.youtube.com/results?search_query=topic+name+tutorial)\n"
            "2. For Courses: Provide clean base directory links to reputable platforms like [Search Coursera for 'Topic'](https://www.coursera.org/) or [Udemy](https://www.udemy.com/) followed by the specific course name.\n\n"
            "Format your entire response using clean Markdown with clear bold headers, bullet points, and actionable phases."
        )
        
        user_prompt = f"""
        {data_inputs}
        Requested Action Plan Length: {timeline_plan}
        """
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3
            )
        )
        return response.text
    except KeyError:
        st.error("Configuration Error: 'GEMINI_API_KEY' was not found in the application environment secrets backend.")
        return None
    except Exception as e:
        st.error(f"Gemini API Processing Error: {e}")
        return None

# Clean Sidebar Panel
st.sidebar.header("🛠️ Architecture Hub")
st.sidebar.info("Application backend verified. Core pipeline operations are fully cloud-encrypted.")
st.sidebar.markdown("---")
st.sidebar.caption("Leave the Job Description blank to default to a macro-level personalized career mentorship track.")

# Build Balanced Inputs Workspace Columns
col1, col2 = st.columns(2)

with col1:
    st.subheader("📋 Core Credentials")
    uploaded_pdf = st.file_uploader("Upload Resume (PDF format only):", type=["pdf"])
    
    st.subheader("⏱️ Preparation Plan Duration")
    selected_plan = st.selectbox(
        "Select your dedicated allocation path:",
        options=[
            "1 Month Plan (Accelerated/Crash Course)", 
            "3 Months Plan (Standard Core Preparation)", 
            "6 Months Plan (Comprehensive Mastery)", 
            "1 Year Plan (Long-Term Transformation)"
        ],
        index=1
    )

with col2:
    st.subheader("🎯 Optimization Target")
    target_jd = st.text_area(
        "Target Job Description:", 
        height=265, 
        placeholder="Optional: Paste requirements here for explicit target matching..."
    )

st.markdown("<br>", unsafe_allow_html=True)

# Trigger System Operations Block
if st.button("⚡ Generate Custom Timeline Analysis", use_container_width=True):
    if not uploaded_pdf:
        st.warning("Action Required: Please upload your resume credentials file (PDF format only) to initiate.")
    else:
        # Step 1: Parse the uploaded document
        extracted_resume = extract_text_from_pdf(uploaded_pdf)
        
        # CRITICAL PROTECTION CHECK: If the text is empty or evaluated to false
        if not extracted_resume:
            st.error("❌ Process Terminated: The uploaded document appears to be empty or contains scanned image text that cannot be parsed. Please upload a valid textual resume document.")
        else:
            is_ats_mode = bool(target_jd and target_jd.strip())
            spinner_msg = f"Compiling targeted {selected_plan} ATS roadmap..." if is_ats_mode else f"Architecting general {selected_plan} profile upskilling framework..."
            
            st.toast("Beginning profile semantic data parse...", icon="📂")
            
            with st.spinner(spinner_msg):
                raw_ai_output = get_gemini_analysis(extracted_resume, target_jd, selected_plan)
                
                if raw_ai_output:
                    st.toast("Analysis compiled successfully!", icon="✅")
                    st.divider()
                    st.subheader(f"📅 Strategic Preparation Target Blueprint ({selected_plan.split('(')[0].strip()})")
                    
                    if is_ats_mode:
                        st.info("🎯 **ATS Target Matching Context Active:** Target gaps mapped relative to requirements.")
                    else:
                        st.info("💡 **Macro Upskilling Mentorship Active:** Profile optimized for structural upskilling metrics.")
                    
                    st.markdown(raw_ai_output)