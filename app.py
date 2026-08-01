import streamlit as st
import re
import math
from collections import Counter
import io

# Optional imports for PDF and Docx
try:
    import pypdf
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    import docx
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False

# Page Configuration
st.set_page_config(
    page_title="AI Resume Screener",
    page_icon="📄",
    layout="centered"
)

def clean_text(text):
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    return text.lower()

def calculate_similarity(text1, text2):
    words1 = clean_text(text1).split()
    words2 = clean_text(text2).split()
    
    vec1 = Counter(words1)
    vec2 = Counter(words2)
    
    intersection = set(vec1.keys()) & set(vec2.keys())
    numerator = sum([vec1[x] * vec2[x] for x in intersection])
    
    sum1 = sum([vec1[x]**2 for x in vec1.keys()])
    sum2 = sum([vec2[x]**2 for x in vec2.keys()])
    denominator = math.sqrt(sum1) * math.sqrt(sum2)
    
    if not denominator:
        return 0.0
    return (numerator / denominator) * 100

def extract_text_from_file(uploaded_file):
    text = ""
    file_extension = uploaded_file.name.split('.')[-1].lower()
    
    if file_extension == 'txt':
        text = str(uploaded_file.read(), "utf-8")
        
    elif file_extension == 'pdf' and PDF_SUPPORT:
        reader = pypdf.PdfReader(uploaded_file)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
                
    elif file_extension in ['docx', 'doc'] and DOCX_SUPPORT:
        doc = docx.Document(uploaded_file)
        for para in doc.paragraphs:
            text += para.text + "\n"
            
    else:
        # Fallback for plain text reading
        try:
            text = str(uploaded_file.read(), "utf-8")
        except:
            pass
            
    return text

st.title("📄 AI Resume Screener")
st.write("Upload Job Description and Candidate Resume (PDF, DOCX, or TXT) to check ATS compatibility.")

st.markdown("---")

job_description = st.text_area("📝 Enter Job Description (JD):", height=150)

# File Upload supporting PDF, DOCX, and TXT
uploaded_file = st.file_uploader("📂 Upload Candidate Resume", type=["pdf", "docx", "txt"])

resume_text = ""
if uploaded_file is not None:
    resume_text = extract_text_from_file(uploaded_file)
    if resume_text.strip():
        st.success(f"Successfully loaded resume: {uploaded_file.name}")
    else:
        st.warning("Could not read text from this file. Please try pasting text or use a different file.")

st.markdown("---")

if st.button("🚀 Analyze Resume"):
    if not job_description.strip() or not resume_text.strip():
        st.error("⚠️ Please fill the Job Description and upload a valid Resume.")
    else:
        with st.spinner("Analyzing..."):
            match_score = calculate_similarity(job_description, resume_text)
            
            stopwords = {'and', 'the', 'to', 'a', 'of', 'in', 'for', 'is', 'on', 'that', 'by', 'this', 'with', 'i', 'you', 'it', 'not', 'or', 'be', 'are'}
            
            jd_words = {w for w in clean_text(job_description).split() if len(w) > 2 and w not in stopwords}
            resume_words = set(clean_text(resume_text).split())
            
            matched = jd_words.intersection(resume_words)
            missing = jd_words - resume_words
            
            st.markdown("---")
            st.header("📊 Results")
            st.metric("🎯 ATS Match Score", f"{match_score:.2f}%")
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("✅ Matched Keywords")
                if matched:
                    st.success(", ".join([w.upper() for w in matched]))
                else:
                    st.info("No matching keywords.")
                    
            with col2:
                st.subheader("❌ Missing Keywords")
                if missing:
                    st.warning(", ".join([w.upper() for w in missing]))
                else:
                    st.success("All main keywords are present!")