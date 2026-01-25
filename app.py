import streamlit as st
import os
import PyPDF2

from db import create_tables, get_connection
from auth import register_user, login_user, get_user_role, change_password
from nlp_utils import clean_text, chunk_text, save_chunks_to_db, detect_language
from summarizer import summarize_chunks, summarize_chunk, fast_summarize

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
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
css_path = os.path.join(BASE_DIR, "styles.css")

if os.path.exists(css_path):
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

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
            "<h2 style='text-align:center;'>📘 Book Summarizer</h2>"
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

# ======================================================
# LANDING PAGE
# ======================================================
if st.session_state.page == "landing":
    
    st.markdown("""
    <div style="text-align:center; max-width:900px; margin:auto;">
        <h2>🚀 What Does This Platform Do?</h2>
        <p style="font-size:16px; color:#444;">
                This platform uses <b>Natural Language Processing (NLP)</b> and
            <b>AI-based summarization techniques</b> to automatically analyze
            large books or documents and generate short, accurate summaries.
            It supports both text and PDF uploads and is designed for scalability,
            security, and real-world usability.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ⚙️ TECHNOLOGIES & TECHNIQUES
    # =======================
    st.markdown("""
    <div style="background:#fafa70; padding:30px; border-radius:12px;">
        <h3>⚙️ Technologies & Techniques Used</h3>
        <ul style="font-size:15px;">
            <li><b>Natural Language Processing (NLP)</b> for text cleaning and analysis</li>
            <li><b>Chunk-based processing</b> to handle large documents efficiently</li>
            <li><b>AI / Transformer-based summarization models</b></li>
            <li><b>Language detection</b> for input validation</li>
            <li><b>Streamlit</b> for interactive web interface</li>
            <li><b>PostgreSQL</b> for secure data storage</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br><br>", unsafe_allow_html=True)

    # ---------- EXPLORE MORE BUTTON ----------
    col_l, col_c, col_r = st.columns([3, 2, 3])
    with col_c:
        if st.button("✨ Explore More", use_container_width=True):
            st.session_state.show_explore_more = not st.session_state.show_explore_more

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------- TOGGLED CONTENT ----------
    if st.session_state.show_explore_more:

        if st.session_state.show_explore_more:

            # =======================
            # ✨ KEY FEATURES
            # =======================
            st.markdown("## ✨ Key Features")

            f1, f2, f3 = st.columns(3)

            with f1:
                st.markdown("""
                ### 📄 Smart Uploads
                - Upload books as **text or PDF**
                - Automatic text extraction
                - Secure storage
                """)

            with f2:
                st.markdown("""
                ### 🧠 AI Summarization
                - NLP-based text cleaning
                - Chunk-wise processing
                - Accurate summary generation
                """)

            with f3:
                st.markdown("""
                ### 🔐 Secure Access
                - User authentication
                - Role-based access (User/Admin)
                - Admin monitoring dashboard
                """)

            st.markdown("<br>", unsafe_allow_html=True)

            # =======================
            # 🎯 WHO IS THIS PLATFORM FOR
            # =======================
            st.markdown("""
            <div style="text-align:center;">
                <h2>🎯 Who Is This Platform For?</h2>
                <p style="color:#555;">
                    Designed for anyone who wants quick insights from large books or documents
                </p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            c1, c2, c3 = st.columns(3)

            card_style = """
                background:#ffffff;
                padding:28px 22px;
                border-radius:16px;
                box-shadow:0 8px 24px rgba(0,0,0,0.08);
                text-align:center;
                min-height:240px;
                display:flex;
                flex-direction:column;
                justify-content:center;
            """

            with c1:
                st.markdown(f"""
                <div style="{card_style}">
                    <h3>🎓 Students</h3>
                    <p style="color:#555; font-size:15px;">
                        Summarize textbooks, notes, and exam material quickly to improve learning efficiency.
                    </p>
                </div>
                """, unsafe_allow_html=True)

            with c2:
                st.markdown(f"""
                <div style="{card_style}">
                    <h3>📚 Researchers</h3>
                    <p style="color:#555; font-size:15px;">
                        Extract key insights from academic papers, journals, and research documents.
                    </p>
                </div>
                """, unsafe_allow_html=True)

            with c3:
                st.markdown(f"""
                <div style="{card_style}">
                    <h3>💼 Professionals</h3>
                    <p style="color:#555; font-size:15px;">
                        Save time by summarizing lengthy reports, manuals, and business documents.
                    </p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br><br>", unsafe_allow_html=True)


    # ---------- ALWAYS VISIBLE CTA ----------
    st.markdown("""
    <div style="text-align:center;">
        <h2>Get Started Now</h2>
        <p>Create an account or log in to start summarizing.</p>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_c, col_r = st.columns([3, 2, 3])

    with col_c:
     if st.button("🚀 Get Started", use_container_width=True):
        st.session_state.page = "login"
        st.rerun()



# ======================================================
# REGISTER
# ======================================================
elif st.session_state.page == "register":

    st.markdown("### Create Account")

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
            "<h2 style='text-align:center;'>📘 Book Summarizer</h2>"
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
    if st.session_state.dashboard_view == "summarize":

        input_type = st.radio(
            "Input Type",
            ["Paste Text", "Upload PDF"],
            horizontal=True
        )

        title = st.text_input("Book Title *")
        author = st.text_input("Author")

        extracted_text = ""
        pdf_bytes = None

        if input_type == "Paste Text":
            extracted_text = st.text_area(
                "Paste text (minimum 500 characters)",
                height=250
            )
            if extracted_text:
                st.caption(f"📏 Input Length: **{count_words(extracted_text)} words**")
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

                if extracted_text:
                    st.caption(f"📏 Extracted Text Length: **{count_words(extracted_text)} words**")
        summary_words = st.number_input(
            "📝 Summary Length (in words)",
            min_value=30,
            max_value=500,
            value=100,
            step=10
        )


        # Convert words → token lengths (approximation)
        min_len = int(summary_words * 1.1)
        max_len = int(summary_words * 1.6)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("📤 Upload"):
                if title and len(extracted_text.strip()) >= 500:
                    lang = detect_language(extracted_text)
                    if lang != "en":
                        st.warning("Only English text is supported.")
                        st.stop()

                    cleaned_text = clean_text(extracted_text)
                    # ✅ Store original input length for analytics
                    st.session_state.original_length = count_words(cleaned_text)

                    st.session_state.latest_text_for_summary = cleaned_text
    
                    conn = get_connection()
                    cur = conn.cursor()

                    cur.execute("""
                        INSERT INTO books (title, author, raw_text, pdf_file, uploaded_by)
                        VALUES (%s, %s, %s, %s, %s)
                        RETURNING id
                    """, (title, author, cleaned_text, pdf_bytes, st.session_state.username))

                    book_id = cur.fetchone()[0]
                    conn.commit()

                    save_chunks_to_db(book_id, chunk_text(cleaned_text))

                    cur.close()
                    conn.close()

                    st.session_state.summary_text = ""
                    st.success("Book uploaded successfully")
                else:
                    st.warning("Title and minimum 500 characters required")

        with col2:
            if st.button("🧠 Generate Summary"):
                if not st.session_state.latest_text_for_summary:
                    st.warning("Upload book first")
                    st.stop()

                with st.spinner("Generating summary (Fast Mode)..."):
                    st.session_state.summary_text = fast_summarize(
                        st.session_state.latest_text_for_summary,
                        max_length=max_len,
                        min_length=min_len
                    )




        if st.session_state.summary_text:

            summary_length = count_words(st.session_state.summary_text)
            original_length = st.session_state.original_length

            if original_length > 0:
                reduction_percentage = round(
                    ((original_length - summary_length) / original_length) * 100, 2
                )
            else:
                reduction_percentage = 0

            st.markdown("### ✨ Summary")
            st.write(st.session_state.summary_text)

            st.markdown("---")
             # 📥 Download Summary Button
            st.download_button(
                label="⬇️ Download Summary",
                data=st.session_state.summary_text,
                file_name="summary.txt",
                mime="text/plain"
            )

            c1, c2, c3 = st.columns(3)

            c1.metric("📏 Original Length", f"{original_length} words")
            c2.metric("🧠 Summary Length", f"{summary_length} words")
            c3.metric("📉 Reduction", f"{reduction_percentage}%")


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
                "Search by title or author",
                value=st.session_state.search_query
            )

            s1, s2 = st.columns(2)

            with s1:
                if st.button("Search"):
                    st.session_state.search_active = True
                    st.session_state.search_query = search.strip()

            with s2:
                if st.button("Clear"):
                    st.session_state.search_active = False
                    st.session_state.search_query = ""

            conn = get_connection()
            cur = conn.cursor()

            if search.strip():
                q = f"%{search.lower()}%"
                cur.execute("""
                    SELECT title, author
                    FROM books
                    WHERE uploaded_by = %s
                    AND (LOWER(title) LIKE %s OR LOWER(COALESCE(author,'')) LIKE %s)
                    ORDER BY upload_date DESC
                """, (st.session_state.username, q, q))
            else:
                cur.execute("""
                    SELECT title, author
                    FROM books
                    WHERE uploaded_by = %s
                    ORDER BY upload_date DESC
                """, (st.session_state.username,))

            books = cur.fetchall()
            cur.close()
            conn.close()

            if books:
                for b in books:
                    st.markdown(f"- **{b[0]}** | {b[1] or 'N/A'}")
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
                COUNT(b.id) AS total_books,
                COALESCE(SUM(LENGTH(b.raw_text)), 0) AS total_text_chars
            FROM users u
            LEFT JOIN books b ON u.username = b.uploaded_by
            WHERE u.role = 'user'
            GROUP BY u.id
            ORDER BY u.id
        """)
        users = cur.fetchall()

        for (
            uid, username, full_name, age, country,
            email, phone, role, total_books, total_text_chars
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