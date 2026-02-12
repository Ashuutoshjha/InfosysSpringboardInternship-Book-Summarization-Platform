import streamlit as st
import os
import PyPDF2

from db import create_tables, get_connection
from auth import register_user, login_user, get_user_role, change_password
from nlp_utils import clean_text, chunk_text, save_chunks_to_db, detect_language,fast_extractive_summary,remove_citation_numbers,restore_paragraphs,fix_spacing_artifacts,order_chunk_summaries
from summarizer import summarize_chunks, summarize_chunk, fast_summarize
from summarizer_engine import HFSummarizer, OrchestratedSummarizer
from pdf_utils import generate_pdf
from tts_utils import text_to_speech
import streamlit.components.v1 as components

import json
base_summarizer = HFSummarizer()
orchestrated_summarizer = OrchestratedSummarizer(base_summarizer)

# ======================================================
# UTILS
# ======================================================
def count_words(text):
    return len(text.split())
 
# ======================================================
# INITIAL SETUP
# ======================================================
create_tables()

st.set_page_config(
    page_title="Book Summarization Platform",
    layout="centered"
)

# ======================================================
# LOAD CSS
# ======================================================
def load_css():
    with open("styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()


# ======================================================
# SESSION STATE
# ======================================================
defaults = {
    "page": "landing",
    "dashboard_view": "summarize",
    "role": None,
    "summary_text": "",
    "latest_text_for_summary": "",
    "search_query": "",
    "search_active": False,
    "admin_view": None,
    "profile_view": None,
    "show_change_password": False,
    "original_length": 0,
    "show_explore_more": False,
    "job_status": "idle",
    "chunk_summaries": [],

}

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ======================================================
# HEADER (LANDING / LOGIN / REGISTER ONLY)
# ======================================================
def render_header():

   left, right = st.columns([9, 1])

   with left:
        st.markdown(
            "<h2 style='text-align:center;'>📘 AetherSum AI</h2>"
            "<p style='text-align:center;'>AI-powered platform for quick insights & key idea extraction</p>",
            unsafe_allow_html=True
        )

   with right:
    if st.session_state.page == "landing":
      if st.button("🔐 Login",key="header_login_btn"):
            st.session_state.page = "login"
            st.rerun()


if st.session_state.page in ["landing", "login", "register"]:
    render_header()

# --------------------------------------------------
# LANDING PAGE
# --------------------------------------------------
if st.session_state.page == "landing":
    st.markdown("<div class='landing-wrapper'>", unsafe_allow_html=True)


    # -------- Intro --------
    st.markdown("""
    <div style="text-align:center; max-width:900px; margin:auto;">
        <h2 style="margin-bottom:8px;">🚀 What Does This Platform Do?</h2>
        <p style="font-size:15px; color:#444;">
            This platform uses <b>Natural Language Processing (NLP)</b> and
            <b>AI-based summarization techniques</b> to automatically analyze
            large books or documents and generate short, accurate summaries.
            It supports both text and PDF uploads and is designed for scalability,
            security, and real-world usability.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # -------- GLOBAL CSS --------
    st.markdown("""
    <style>
    h2 { margin-top: 16px; margin-bottom: 12px; }

    .tech-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 14px;
        margin-top: 10px;
    }

    .tech-card {
        background: #ffffff;
        border-radius: 14px;
        padding: 14px;
        box-shadow: 0 8px 20px rgba(0,0,0,0.08);
        border-left: 5px solid #6366f1;
    }

    .tech-title {
        font-weight: 700;
        font-size: 16px;
        margin-bottom: 4px;
    }

    .tech-desc {
        font-size: 14px;
        color: #555;
    }

    .card-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 18px;
        margin-top: 12px;
    }

    .card {
        background: #ffffff;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 10px 24px rgba(0,0,0,0.08);
        border-top: 5px solid #38bdf8;
        transition: all 0.25s ease;
    }

    .card:hover {
        transform: translateY(-6px);
        box-shadow: 0 18px 38px rgba(0,0,0,0.15);
    }

    .card h3 {
        margin: 0 0 10px 0;
        font-size: 18px;
    }

    .card ul {
        padding-left: 18px;
        margin: 0;
    }

    .card li {
        font-size: 14px;
        margin-bottom: 6px;
        color: #334155;
    }

    .card p {
        font-size: 14px;
        color: #334155;
        margin: 0;
    }
    </style>
    """, unsafe_allow_html=True)

    # -------- Technologies --------
    st.markdown("## ⚙️ Technologies & Techniques Used")

    st.markdown("""
    <div class="tech-container">
        <div class="tech-card"><div class="tech-title">NLP</div><div class="tech-desc">Text cleaning & analysis</div></div>
        <div class="tech-card"><div class="tech-title">Chunk Processing</div><div class="tech-desc">Handles large documents</div></div>
        <div class="tech-card"><div class="tech-title">Transformer Models</div><div class="tech-desc">Context-aware summarization</div></div>
        <div class="tech-card"><div class="tech-title">Language Detection</div><div class="tech-desc">Auto language validation</div></div>
        <div class="tech-card"><div class="tech-title">Streamlit</div><div class="tech-desc">Interactive UI</div></div>
        <div class="tech-card"><div class="tech-title">PostgreSQL</div><div class="tech-desc">Secure data storage</div></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <h2 class="section-title">✨ Key Features</h2>

    <div class="card-grid">
    <div class="card">
        <h3>📄 Smart Uploads</h3>
        <ul>
        <li>PDF & Text support</li>
        <li>Auto extraction</li>
        <li>Handles large documents smoothly</li>
        <li>Error-free upload validation</li>
        </ul>
    </div>

    <div class="card">
        <h3>🧠 AI Summarization</h3>
        <ul>
        <li>NLP cleaning</li>
        <li>Chunk-wise summary</li>
        <li>Context-aware summaries</li>
        <li>Adjustable summary length</li>
        </ul>
    </div>

    <div class="card">
        <h3>🔐 Secure Access</h3>
        <ul>
        <li>Login system</li>
        <li>Admin dashboard</li>
        <li>Role-based access management</li>
        <li>Secure data handling</li>
        </ul>
    </div>

    <!-- ✅ NEW CARD -->
  <div class="card">
    <h3>🔊 Audio Summary</h3>
    <ul>
      <li>Text-to-speech playback</li>
      <li>Hands-free listening</li>
      <li>Clear and natural voice output</li>
      <li>Supports long summaries</li>
    </ul>
  </div>
  </div>
    """, unsafe_allow_html=True)

    # -------- Audience --------
    st.markdown("""
    <h2 class="section-title">🎯 Who Is This Platform For?</h2>

    <div class="card-grid">
    <div class="card">
        <h3>🎓 Students</h3>
        <ul>
      <li>Quick textbook summaries</li>
      <li>Exam & revision preparation</li>
      <li>Save time on lengthy chapters</li>
      <li>Better concept understanding</li>
    </ul>
    </div>

    <div class="card">
        <h3>📚 Researchers</h3>
        <ul>
      <li>Extract insights fast</li>
      <li>Summarize research papers</li>
      <li>Literature review assistance</li>
      <li>Focus on key findings</li>
    </ul>
    </div>

    <div class="card">
        <h3>💼 Professionals</h3>
        <ul>
      <li>Save time on reports</li>
      <li>Summarize manuals & documents</li>
      <li>Quick decision-making support</li>
      <li>Boost productivity</li>
    </ul>
    </div>

    <div class="card">
    <h3>🧑‍🏫 Educators</h3>
    <ul>
      <li>Create lesson summaries</li>
      <li>Simplify teaching material</li>
      <li>Prepare notes efficiently</li>
      <li>Save lesson planning time</li>
    </ul>
    </div>
    </div>

    """, unsafe_allow_html=True)


    # -------- CTA --------
    st.markdown("""
    <div style="text-align:center; margin-top:24px;">
        <h2>Get Started Now</h2>
        <p>Create an account or log in to start summarizing</p>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_c, col_r = st.columns([3, 2, 3])
    with col_c:
        if st.button("🚀 Get Started", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


# ======================================================
# REGISTER
# ======================================================
elif st.session_state.page == "register":

    st.markdown(
        """
        <div style="text-align:center;">
            <h2>Create Account</h2>
        </div>
        """,
        unsafe_allow_html=True
    )

    role = st.selectbox("Register as", ["user", "admin"])
    admin_passcode = st.text_input("Admin Passcode", type="password") if role == "admin" else None

    full_name = age = country = email = phone = None
    if role == "user":
        full_name = st.text_input("Full Name")
        age = st.number_input("Age", 1, 120)
        country = st.text_input("Country")
        email = st.text_input("Email")
        phone = st.text_input("Phone")

    with st.form("register_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Register")

    if submit:
        success, msg = register_user(username, password, role, admin_passcode, full_name, age, country, email, phone)
        if success:
            st.success("Registered successfully")
            st.session_state.page = "login"
            st.rerun()
        else:
            st.error(msg)

    if st.button("Already have an account? Login"):
        st.session_state.page = "login"
        st.rerun()

# ======================================================
# LOGIN
# ======================================================
elif st.session_state.page == "login":

    # ---------- Title ----------
    st.markdown(
        """
        <div style="text-align:center;">
            <h2>Login</h2>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ---------- Login Form ----------
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password",type="password")

        # Buttons on same row
        col_login, col_register = st.columns(2)

        with col_login:
            login_clicked = st.form_submit_button(
                "Login",
                key="login_submit"
            )

        with col_register:
            register_clicked = st.form_submit_button(
                "New User ? Register",
                key="register_submit"
            )

    # ---------- Logic ----------
    if login_clicked:
        if login_user(username, password):
            st.session_state.username = username
            st.session_state.role = get_user_role(username)
            st.session_state.page = (
                "admin_dashboard"
                if st.session_state.role == "admin"
                else "dashboard"
            )
            st.rerun()
        else:
            st.error("Invalid credentials")

    if register_clicked:
        st.session_state.page = "register"
        st.rerun()

# ======================================================
# DASHBOARD HEADER WITH PROFILE TOGGLE
# ======================================================
elif st.session_state.page == "dashboard" and st.session_state.role == "user":

    left, right = st.columns([9, 1])

    with left:
        st.markdown(
            "<h2 style='text-align:center;'>📘 AetherSum AI</h2>"
            "<p style='text-align:center;'>AI-powered platform for quick insights & key idea extraction</p>",
            unsafe_allow_html=True
        )

    with right:
        # ---- initials ----
        initials = st.session_state.username[0].upper()
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "SELECT full_name FROM users WHERE username=%s",
                (st.session_state.username,)
            )
            full_name = cur.fetchone()[0]
            cur.close()
            conn.close()

            if full_name and len(full_name.split()) >= 2:
                initials = (
                    full_name.split()[0][0].upper()
                    + full_name.split()[-1][0].upper()
                )
        except:
            pass

        # ---- ONE REAL STREAMLIT BUTTON ----
        if st.button(initials, key="profile_toggle"):
            st.session_state.dashboard_view = (
                "profile"
                if st.session_state.dashboard_view != "profile"
                else "summarize"
            )

# ======================================================
# USER DASHBOARD
# ======================================================
# elif st.session_state.page == "dashboard" and st.session_state.role == "user":

    st.markdown(f"### 👤 Welcome {st.session_state.username}")

# Small spacing
    st.markdown("<br>", unsafe_allow_html=True)
    # ==================================================
    # 🔹 SUMMARIZE VIEW (UNCHANGED FUNCTIONALITY)
    # ==================================================
    if "is_uploaded" not in st.session_state:
      st.session_state.is_uploaded = False

    if "last_input_text" not in st.session_state:
      st.session_state.last_input_text = ""


    if st.session_state.dashboard_view == "summarize":

        # -----------------------------
        # Input section
        # -----------------------------
        input_type = st.radio(
            "Input Type",
            ["Paste Text", "Upload PDF"],
            horizontal=True
        )

        title = st.text_input("Book Title *")
        author = st.text_input("Author")

        extracted_text = ""
        pdf_bytes = None

        # -----------------------------
        # Paste Text
        # -----------------------------
        if input_type == "Paste Text":
            extracted_text = st.text_area(
                "Paste text (minimum 500 characters)",
                height=250
            )

            if extracted_text:
                st.caption(f"📏 Input Length: **{count_words(extracted_text)} words**")

        # -----------------------------
        # Upload PDF
        # -----------------------------
        else:
            pdf = st.file_uploader("Upload PDF", type=["pdf"])
            if pdf:
                pdf_bytes = pdf.read()
                pdf.seek(0)

                reader = PyPDF2.PdfReader(pdf)
                pages_text = []

                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        page_text = page_text.replace("Mail Online", "")
                        page_text = page_text.replace("Back to Top", "")
                        page_text = page_text.replace("Back to", "")
                        pages_text.append(page_text)

                extracted_text = "\n".join(pages_text)

                if not extracted_text.strip():
                    st.error("PDF contains no extractable text.")
                    st.stop()

                st.caption(f"📏 Extracted Text Length: **{count_words(extracted_text)} words**")

        # -----------------------------
        # 🔧 CLEAN & NORMALIZE TEXT (ONCE)
        # -----------------------------
        if extracted_text:
            raw_text = extracted_text

            text = clean_text(raw_text)
            text = remove_citation_numbers(text)
            text = restore_paragraphs(text)

            st.session_state.latest_text_for_summary = text
            st.session_state.original_length = count_words(text)

            # 🔥 RESET ONLY IF INPUT CHANGED
            if text != st.session_state.last_input_text:
                st.session_state.is_uploaded = False
                st.session_state.last_input_text = text

        # -----------------------------
        # Summary controls
        # -----------------------------
        summary_words = st.number_input(
            "📝 Summary Length (in words)",
            min_value=30,
            max_value=500,
            value=100,
            step=10
        )

        col_f1, col_f2 = st.columns(2)

        with col_f1:
            summary_format = st.selectbox(
                "Format",
                ["Paragraph", "Bullet Points"]
            )

        with col_f2:
            summary_tone = st.selectbox(
                "Tone",
                ["Neutral", "Academic", "Simple"]
            )

        min_len = int(summary_words * 1.1)
        max_len = int(summary_words * 1.6)

        mode = st.radio(
            "Summarization Mode",
            ["Fast", "Accurate (Chunk-based)"],
            horizontal=True
        )

        if mode == "Accurate (Chunk-based)":
            chunk_size = st.slider(
                "Chunk size (words)",
                min_value=500,
                max_value=1200,
                value=900
            )

        col1, col2 = st.columns(2)

        # -----------------------------
        # Upload button
        # -----------------------------
        with col1:
            if st.button("📤 Upload"):
                if not title or len(extracted_text.strip()) < 500:
                    st.warning("Title and minimum 500 characters required")
                    st.stop()

                lang = detect_language(extracted_text)
                if lang != "en":
                    st.warning("Only English text is supported.")
                    st.stop()

                cleaned_text = st.session_state.latest_text_for_summary

                conn = get_connection()
                cur = conn.cursor()

                auto_tags = "summary, document"
                if title:
                    auto_tags += f", {title.lower()}"
                if author:
                    auto_tags += f", {author.lower()}"

                cur.execute(
                    """
                    INSERT INTO books (title, author, tags, raw_text, pdf_file, uploaded_by)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        title,
                        author,
                        auto_tags,
                        cleaned_text,
                        pdf_bytes,
                        st.session_state.username
                    )
                )




                book_id = cur.fetchone()[0]
                st.session_state.current_book_id = book_id

                # ✅ COMMIT FIRST (THIS IS THE FIX)
                conn.commit()

                # ✅ NOW child inserts are safe
                save_chunks_to_db(book_id, chunk_text(cleaned_text))

                cur.close()
                conn.close()

                st.session_state.is_uploaded = True

                st.session_state.summary_text = ""
                st.success("Book uploaded successfully")

        # -----------------------------
        # Generate summary
        # -----------------------------
        with col2:
            if st.button("🧠 Generate Summary"):

                if st.session_state.job_status == "running":
                    st.warning("Summarization already in progress.")
                    st.stop()

                if not st.session_state.is_uploaded:
                    st.error("❌ Upload the book first. Summary cannot be generated.")
                    st.stop()

                st.session_state.job_status = "running"
                st.session_state.chunk_summaries = []

                with st.spinner("Generating summary..."):
                    try:
                        if mode == "Fast":
                            summary = fast_extractive_summary(
                                st.session_state.latest_text_for_summary,
                                summary_words
                            )

                        else:
                            # -------- STEP 1: Chunk document --------
                            chunks = chunk_text(
                                st.session_state.latest_text_for_summary,
                                max_words=chunk_size
                            )

                            progress = st.progress(0)
                            chunk_summaries = []

                            # -------- STEP 2: Summarize chunks (ORDER SAFE) --------
                            per_chunk_words = max(80, summary_words // len(chunks))

                            for i, chunk in enumerate(chunks):
                                cs = base_summarizer.summarize(
                                    chunk,
                                    min_len=int(per_chunk_words * 1.2),
                                    max_len=int(per_chunk_words * 1.6)
                                )
                                chunk_summaries.append(cs)
                                progress.progress((i + 1) / len(chunks))

                            st.session_state.chunk_summaries = chunk_summaries

                            # ✅ JOIN — DO NOT REORDER, DO NOT RE-SUMMARIZE
                            summary = "\n\n".join(chunk_summaries)

                        # -------- FINAL CLEANUP ONLY --------
                        summary = fix_spacing_artifacts(summary)
                        summary = clean_text(summary)
                        # ✅ SAVE SUMMARY TO DATABASE (ADD THIS BLOCK)
                        conn = get_connection()
                        cur = conn.cursor()

                        cur.execute("""
                            INSERT INTO summaries (book_id, summary_text, created_at)
                            VALUES (%s, %s, NOW())
                        """, (
                            st.session_state.current_book_id,
                            summary
                        ))

                        conn.commit()
                        cur.close()
                        conn.close()

                        st.session_state.summary_text = summary
                        st.session_state.job_status = "completed"

                    except Exception as e:
                        st.session_state.job_status = "failed"
                        st.error(f"Summarization failed: {e}")
                        st.stop()

                st.success("✅ Summarization completed")


        # -----------------------------
        # Display summary
        # -----------------------------
        if st.session_state.summary_text:

            summary = st.session_state.summary_text

            if summary_tone == "Simple":
                summary = summary.replace("utilize", "use").replace("demonstrates", "shows")
            elif summary_tone == "Academic":
                summary = summary.replace("shows", "demonstrates").replace("use", "utilize")

            if summary_format == "Bullet Points":
                summary = "\n".join(
                    f"- {s.strip()}."
                    for s in summary.split(". ")
                    if s.strip()
                )

            st.markdown("### ✨ Summary")
            st.write(summary)

            # -----------------------------
            # Voice playback
            # -----------------------------
            final_summary = st.session_state.summary_text
            st.subheader("🔊 Listen to Summary")

            if st.button("▶️ Play Voice Summary"):
                with st.spinner("Generating voice..."):
                    audio_path = text_to_speech(final_summary)
                    if audio_path:
                        with open(audio_path, "rb") as audio_file:
                            st.audio(audio_file.read(), format="audio/mp3")

            # ⏱ Optional audio length estimate (NO speed involved)
            word_count = len(final_summary.split())
            minutes = word_count / 150  # natural speech rate
            st.caption(f"⏱ Approx audio length: {minutes:.1f} min")






            


            c1, c2, c3 = st.columns(3)

            c1.metric(
                "📏 Original Length",
                f"{st.session_state.original_length} words"
            )

            c2.metric(
                "🧠 Summary Length",
                f"{count_words(st.session_state.summary_text)} words"
            )

            reduction_percentage = (
                round(
                    (
                        st.session_state.original_length
                        - count_words(st.session_state.summary_text)
                    ) / st.session_state.original_length * 100,
                    2
                )
                if st.session_state.original_length > 0
                else 0
            )

            c3.metric(
                "📉 Reduction",
                f"{reduction_percentage}%"
            )



        # ---------- LOGOUT ----------
        if st.button("Logout",key="logout"):
            st.session_state.clear()
            st.session_state.page = "login"
            st.rerun()
    # ==================================================
    # 🔹 PROFILE VIEW (FIXED & WORKING)
    # ==================================================
    elif st.session_state.dashboard_view == "profile":

        st.markdown("## 👤 My Profile")

        conn = get_connection()
        cur = conn.cursor()

        # ---------- USER INFO ----------
        cur.execute("""
            SELECT full_name, age, country, email, phone
            FROM users
            WHERE username = %s
        """, (st.session_state.username,))
        user = cur.fetchone()
        

        # ---------- BOOK COUNT ----------
        cur.execute("""
            SELECT COUNT(*)
            FROM books
            WHERE uploaded_by = %s
        """, (st.session_state.username,))
        total_books = cur.fetchone()[0]

        cur.close()
        conn.close()

        if user:
            full_name, age, country, email, phone = user

            st.markdown(f"""
            **Username:** {st.session_state.username}  
            **Full Name:** {full_name or 'N/A'}  
            **Age:** {age or 'N/A'}  
            **Country:** {country or 'N/A'}  
            **Email:** {email or 'N/A'}  
            **Phone:** {phone or 'N/A'}  

            📚 **Books Uploaded:** {total_books}
            """)  
            st.markdown("---")
        # ==================================================
        # 🔐 CHANGE PASSWORD (TOGGLE)
        # ==================================================
        if st.button("🔐 Change Password"):
            st.session_state.show_change_password = not st.session_state.show_change_password

        if st.session_state.show_change_password:

            old_pass = st.text_input("Current Password", type="password")
            new_pass = st.text_input("New Password", type="password")
            confirm_pass = st.text_input("Confirm New Password", type="password")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Update Password"):
                    if not old_pass or not new_pass or not confirm_pass:
                        st.warning("All fields are required")
                    elif new_pass != confirm_pass:
                        st.error("New passwords do not match")
                    elif len(new_pass) < 6:
                        st.warning("Password must be at least 6 characters")
                    else:
                        success, msg = change_password(
                            st.session_state.username,
                            old_pass,
                            new_pass
                        )
                        if success:
                            st.success(msg)
                            st.session_state.show_change_password = False
                        else:
                            st.error(msg)

            with col2:
                if st.button("Cancel"):
                    st.session_state.show_change_password = False

        # ==================================================
        # 🔘 PROFILE SECTION BUTTONS
        # ==================================================
        b1, b2 = st.columns(2)

        with b1:
            if st.button("📚 Uploaded Books",use_container_width=True):
               if st.session_state.profile_view == "uploaded":
                  st.session_state.profile_view = None
               else:
                  st.session_state.profile_view = "uploaded"

        with b2:
            if st.button("🔍 Search Books",use_container_width=True):
               if st.session_state.profile_view == "search":
                  st.session_state.profile_view = None
               else:
                  st.session_state.profile_view = "search"


        # ==================================================
        # 📚 UPLOADED BOOKS VIEW
        # ==================================================
        if st.session_state.profile_view == "uploaded":

            st.markdown("### 📚 Uploaded Books")

            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT title, author, upload_date, raw_text, pdf_file
                FROM books
                WHERE uploaded_by = %s
                ORDER BY upload_date DESC
            """, (st.session_state.username,))

            books = cur.fetchall()
            cur.close()
            conn.close()

            if books:
                for title, author, upload_date, raw_text, pdf_file in books:

                    file_type = "PDF" if pdf_file is not None else "Text"
                    text_length = len(raw_text) if raw_text else 0

                    with st.expander(f"📘 {title} ({file_type})"):

                        st.markdown(f"""
                        **Author:** {author or 'N/A'}  
                        **Uploaded On:** {upload_date.strftime('%d %b %Y')}  
                        **Content Length:** {text_length} characters
                        """)

                        # ---------- TEXT PREVIEW ----------
                        if pdf_file is None and raw_text:
                            st.markdown("**📝 Text Preview:**")
                            st.text_area(
                                "",
                                raw_text,
                                height=200,
                                disabled=True
                            )

                        # ---------- PDF DOWNLOAD ----------
                        if pdf_file is not None:
                            pdf_data = (
                                bytes(pdf_file)
                                if isinstance(pdf_file, memoryview)
                                else pdf_file
                            )

                            st.download_button(
                                "⬇️ Download PDF",
                                pdf_data,
                                file_name=f"{title}.pdf",
                                mime="application/pdf"
                            )
            else:
                st.info("No books uploaded yet.")

        # ==================================================
        # 🔍 SEARCH VIEW
        # ==================================================
        elif st.session_state.profile_view == "search":

            st.markdown("### 🔍 Search Your Uploaded Books")

            search = st.text_input(
                "Search by title, author, or tags",
                value=st.session_state.search_query
            )

            s1, s2 = st.columns(2)

            with s1:
                if st.button("Search"):
                    if search.strip():
                        st.session_state.search_active = True
                        st.session_state.search_query = search.strip()
                    else:
                        st.warning("Enter something to search")

            with s2:
                if st.button("Clear"):
                    st.session_state.search_active = False
                    st.session_state.search_query = ""

            # -----------------------------
            # 🚫 DO NOTHING BY DEFAULT
            # -----------------------------
            if not st.session_state.search_active:
                st.info("Start typing and click **Search** to see results.")
                st.stop()

            # -----------------------------
            # 🔍 SEARCH EXECUTION
            # -----------------------------
            conn = get_connection()
            cur = conn.cursor()

            q = f"%{st.session_state.search_query.lower()}%"

            cur.execute(
                """
                SELECT title, author
                FROM books
                WHERE uploaded_by = %s
                AND (
                    LOWER(title) LIKE %s
                    OR LOWER(COALESCE(author,'')) LIKE %s
                    OR LOWER(COALESCE(tags,'')) LIKE %s
                )
                ORDER BY upload_date DESC
                """,
                (st.session_state.username, q, q, q)
            )

            books = cur.fetchall()
            cur.close()
            conn.close()

            # -----------------------------
            # 📌 DISPLAY RESULTS
            # -----------------------------
            if books:
                for title, author in books:
                    if author:
                        st.markdown(f"- **{title}** | {author}")
                    else:
                        st.markdown(f"- **{title}**")
            else:
                st.info("No matching books found.")


        # ---------- LOGOUT ----------
        if st.button("Logout"):
            st.session_state.clear()
            st.session_state.page = "login"
            st.rerun()


# ======================================================
# ADMIN DASHBOARD
# ======================================================
elif st.session_state.page == "admin_dashboard" and st.session_state.role == "admin":

    st.markdown("<div class='dashboard'>", unsafe_allow_html=True)
    st.markdown(f"### 🛡️ Welcome Admin — {st.session_state.username}")

    conn = get_connection()
    cur = conn.cursor()
    # ==========================
    # 📊 SYSTEM STATS (TOP)
    # ==========================
    cur.execute("SELECT COUNT(*) FROM users WHERE role='user'")
    total_users = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM books")
    total_books = cur.fetchone()[0]

    try:
      cur.execute("SELECT COUNT(*) FROM summaries")
      total_summaries = cur.fetchone()[0]
    except:
      total_summaries = 0

    c1, c2, c3 = st.columns(3)
    c1.metric("👥 Total Users", total_users)
    c2.metric("🧠 Total Summaries", total_books)

    st.markdown("---")

    # ==================================================
    # ⚙️ ADMINISTRATIVE ACTIONS (TOGGLE BUTTONS)
    # ==================================================
    st.markdown("##  Administrative Actions")

    b1, b2 = st.columns(2)

    with b1:
        if st.button("👥 Registered Users",use_container_width=True):
            if st.session_state.admin_view == "users":
                st.session_state.admin_view = None
            else:
                st.session_state.admin_view = "users"

    with b2:
        if st.button("📚 Review Books",use_container_width=True):
            if st.session_state.admin_view == "books":
                st.session_state.admin_view = None
            else:
                st.session_state.admin_view = "books"

    st.markdown("---")

    # ==================================================
    # 👥 REGISTERED USERS SECTION (HIDDEN BY DEFAULT)
    # ==================================================
    if st.session_state.admin_view == "users":

        st.markdown("## 👥 Users & Activity Overview")

        cur.execute("""
            SELECT
                u.id,
                u.username,
                u.full_name,
                u.age,
                u.country,
                u.email,
                u.phone,
                u.role,
                COUNT(DISTINCT b.id) AS total_books,
                COUNT(DISTINCT s.id) AS total_summaries,
                COALESCE(SUM(LENGTH(b.raw_text)), 0) AS total_text_chars
            FROM users u
            LEFT JOIN books b ON u.username = b.uploaded_by
            LEFT JOIN summaries s ON b.id = s.book_id
            WHERE u.role = 'user'
            GROUP BY u.id
            ORDER BY u.id
        """)


        users = cur.fetchall()

        for (
            uid, username, full_name, age, country,
            email, phone, role,
            total_books, total_summaries, total_text_chars
        ) in users:


            with st.expander(f"👤 {username} ({role})"):

                st.markdown(f"""
                *Name:* {full_name or 'N/A'}  
                *Age:* {age or 'N/A'}  
                *Country:* {country or 'N/A'}  
                *Email:* {email or 'N/A'}  
                *Phone:* {phone or 'N/A'}  

                ---
                📝 *Total Text Uploaded for Summarization:* {total_text_chars} characters
                """)

                toggle_key = f"show_books_{uid}"
                if toggle_key not in st.session_state:
                    st.session_state[toggle_key] = False

                if st.button(f"📚 Books Uploaded: {total_books}", key=f"books_btn_{uid}"):
                    st.session_state[toggle_key] = not st.session_state[toggle_key]

                if st.session_state[toggle_key]:

                    cur.execute("""
                        SELECT title, raw_text, pdf_file
                        FROM books
                        WHERE uploaded_by = %s
                        ORDER BY upload_date DESC
                    """, (username,))
                    user_books = cur.fetchall()

                    pdf_count = sum(1 for b in user_books if b[2] is not None)
                    text_count = sum(1 for b in user_books if b[2] is None)

                    st.markdown(f"""
                    ### 📊 Upload Breakdown
                    - 📄 PDFs Uploaded: **{pdf_count}**
                    - 📝 Text Uploads: **{text_count}**
                    """)

                    # TEXT UPLOADS
                    for title, raw_text, pdf_file in user_books:
                        if pdf_file is None:
                            with st.expander(f"📝 {title} (Text)"):
                                st.text_area(
                                    "Uploaded Text",
                                    raw_text,
                                    height=200,
                                    disabled=True
                                )

                    # PDF UPLOADS
                    for title, raw_text, pdf_file in user_books:
                        if pdf_file is not None:
                            pdf_data = bytes(pdf_file) if isinstance(pdf_file, memoryview) else pdf_file
                            st.download_button(
                                label=f"⬇️ Download {title}",
                                data=pdf_data,
                                file_name=f"{title}.pdf",
                                mime="application/pdf",
                                key=f"pdf_{uid}_{title}"
                            )

                    # ==========================
                    # 🧾 SUMMARIES SECTION
                    # ==========================

                    summary_toggle_key = f"show_summaries_{uid}"
                    if summary_toggle_key not in st.session_state:
                        st.session_state[summary_toggle_key] = False

                    if st.button(
                        f"🧾 Summaries Generated: {total_summaries}",
                        key=f"summaries_btn_{uid}"
                    ):
                        st.session_state[summary_toggle_key] = not st.session_state[summary_toggle_key]

                    if st.session_state[summary_toggle_key]:

                        cur.execute("""
                            SELECT
                                s.id,
                                b.title,
                                s.summary_text,
                                s.created_at
                            FROM summaries s
                            JOIN books b ON s.book_id = b.id
                            WHERE b.uploaded_by = %s
                            ORDER BY s.created_at DESC
                        """, (username,))

                        summaries = cur.fetchall()

                        if not summaries:
                            st.info("No summaries generated yet.")
                        else:
                            for sid, book_title, summary_text, created_at in summaries:

                                st.markdown(f"### 📄 {book_title or 'Untitled'}")
                                st.caption(f"🕒 Created at: {created_at}")

                                # ✅ FULL SUMMARY SHOWN DIRECTLY
                                st.text_area(
                                    label="Summary",
                                    value=summary_text,
                                    height=250,
                                    disabled=True,
                                    key=f"summary_view_{sid}"
                                )

                                st.download_button(
                                    label="⬇️ Download Summary",
                                    data=summary_text,
                                    file_name=f"{book_title or 'summary'}_{sid}.txt",
                                    mime="text/plain",
                                    key=f"download_summary_{sid}"
                                )

                                st.markdown("---")



                if role != "admin":
                    if st.button("🗑️ Delete User", key=f"delete_user_{uid}"):
                        cur.execute("DELETE FROM users WHERE id=%s", (uid,))
                        conn.commit()
                        st.success("User deleted successfully")
                        st.rerun()

    # ==================================================
    # 📚 REVIEW BOOKS SECTION (HIDDEN BY DEFAULT)
    # ==================================================
    if st.session_state.admin_view == "books":

        st.markdown("## 📚 All Books")

        cur.execute("""
            SELECT id, title, author, uploaded_by
            FROM books
            ORDER BY upload_date DESC
        """)
        books = cur.fetchall()

        for bid, title, author, uploader in books:
            with st.expander(f"{title} (by {uploader})"):
                new_title = st.text_input("Title", title, key=f"t{bid}")
                new_author = st.text_input("Author", author or "", key=f"a{bid}")

                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Update", key=f"u{bid}"):
                        cur.execute(
                            "UPDATE books SET title=%s, author=%s WHERE id=%s",
                            (new_title, new_author, bid)
                        )
                        conn.commit()
                        st.success("Book updated")
                        st.rerun()

                with col2:
                    if st.button("Delete", key=f"d{bid}"):
                        cur.execute("DELETE FROM books WHERE id=%s", (bid,))
                        conn.commit()
                        st.success("Book deleted")
                        st.rerun()

    cur.close()
    conn.close()

    if st.button("Logout"):
        st.session_state.clear()
        st.session_state.page = "login"
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)



# ======================================================
# FALLBACK
# ======================================================
else:
    st.session_state.page = "landing"