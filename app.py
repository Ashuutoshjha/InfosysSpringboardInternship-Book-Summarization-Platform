import streamlit as st
import os
import PyPDF2

from db import create_tables, get_connection
from auth import register_user, login_user, get_user_role
from nlp_utils import clean_text, chunk_text, save_chunks_to_db
from summarizer import summarize_chunk

# ================= INITIAL SETUP =================
create_tables()

st.set_page_config(
    page_title="Book Summarization Platform",
    layout="centered"
)

# ================= LOAD CSS =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
css_path = os.path.join(BASE_DIR, "styles.css")
if os.path.exists(css_path):
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ================= SESSION STATE =================
if "page" not in st.session_state:
    st.session_state.page = "login"
if "role" not in st.session_state:
    st.session_state.role = None
if "summary_text" not in st.session_state:
    st.session_state.summary_text = ""
if "current_text" not in st.session_state:
    st.session_state.current_text = ""
if "latest_text_for_summary" not in st.session_state:
    st.session_state.latest_text_for_summary = ""
if "search_query" not in st.session_state:
    st.session_state.search_query = ""

if "search_active" not in st.session_state:
    st.session_state.search_active = False
if "admin_view" not in st.session_state:
    st.session_state.admin_view = None

if "admin_view" not in st.session_state:
    st.session_state.admin_view = None   # nothing visible initially
if "admin_view" not in st.session_state:
    st.session_state.admin_view = "users"   # default



# ================= HEADER =================
st.markdown("<h1 style='text-align:center;'>📘 Book Summarization Platform</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>AI-powered platform for quick insights & key idea extraction</p>", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)

# ======================================================
# REGISTER
# ======================================================
if st.session_state.page == "register":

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
        success, msg = register_user(
            username, password, role,
            admin_passcode, full_name, age, country, email, phone
        )
        if success:
            st.success("Registered successfully. Please login.")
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

    st.markdown("### Login")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login = st.form_submit_button("Login")

    if login and login_user(username, password):
        st.session_state.username = username
        st.session_state.role = get_user_role(username)
        st.session_state.page = (
    "admin_dashboard"
    if st.session_state.role == "admin"
    else "dashboard"
)

    elif login:
        st.error("Invalid credentials")
        st.markdown("---")

    if st.button("🆕 New user? Register"):
        st.session_state.page = "register"
        st.rerun()

# ======================================================
# USER DASHBOARD
# ======================================================
elif st.session_state.page == "dashboard" and st.session_state.role == "user":

    st.markdown(f"### 👤 Welcome {st.session_state.username}")

    # ---------- INPUT ----------
    input_type = st.radio("Input Type", ["Paste Text", "Upload PDF"], horizontal=True)
    title = st.text_input("Book Title *")
    author = st.text_input("Author")

    extracted_text = ""
    pdf_bytes= None
    if input_type == "Paste Text":
        extracted_text = st.text_area("Paste text (minimum 500 characters)", height=250)
    else:
        pdf = st.file_uploader("Upload PDF", type=["pdf"])
        if pdf:
           pdf_bytes = pdf.read() 
           pdf.seek(0)
           reader = PyPDF2.PdfReader(pdf)
           extracted_text = "\n".join(
                [p.extract_text() for p in reader.pages if p.extract_text()]
            )

    # ✅ ALWAYS update current_text (but NOT summary state)
    # if extracted_text.strip():
    #     st.session_state.current_text = extracted_text

    # ---------- SUMMARY LENGTH ----------
    summary_choice = st.radio(
        "Summary Length",
        ["50 words", "75 words", "100 words"],
        horizontal=True
    )

    length_map = {
        "50 words": (90, 40),
        "75 words": (130, 60),
        "100 words": (180, 90)
    }
    max_len, min_len = length_map[summary_choice]

    col1, col2 = st.columns(2)

    # ---------- UPLOAD BOOK ----------
    with col1:
     if st.button("📤 Upload Book"):
        if title and len(extracted_text.strip()) >= 500:

            # ✅ NOW update session state
            st.session_state.current_text = extracted_text
            st.session_state.latest_text_for_summary = extracted_text

            conn = get_connection()
            cur = conn.cursor()

            cur.execute(
                """
                INSERT INTO books (title, author, raw_text,pdf_file, uploaded_by)
                VALUES (%s, %s, %s, %s,%s)
                RETURNING id
                """,
                (title, author, extracted_text,pdf_bytes, st.session_state.username)
            )
            book_id = cur.fetchone()[0]
            conn.commit()

            save_chunks_to_db(
                book_id,
                chunk_text(clean_text(extracted_text))
            )

            cur.close()
            conn.close()
            st.session_state.summary_text = ""

            st.success("Book uploaded successfully")

        else:
            st.warning("Title and minimum 500 characters required")


    # ---------- SUMMARIZE ----------
    with col2:
        if st.button("🧠 Summarize"):

            if not st.session_state.latest_text_for_summary.strip():
                st.warning("❗ Please upload the book first before generating summary.")
                st.stop()

            with st.spinner("Generating summary..."):
                st.session_state.summary_text = summarize_chunk(
                    st.session_state.latest_text_for_summary[:3000],
                    max_length=max_len,
                    min_length=min_len
                )

    # ---------- SUMMARY OUTPUT ----------
    if st.session_state.summary_text:
        st.markdown("### ✨ Summary")
        st.write(st.session_state.summary_text)
        st.caption(f"Word count: {len(st.session_state.summary_text.split())}")
        st.download_button(
            "⬇️ Download Summary",
            st.session_state.summary_text,
            file_name="summary.txt"
        )

    # ---------- SEARCH BOOKS ----------
    st.markdown("### 📚 Your Uploaded Books")
    search = st.text_input("Search by title or author",
    value=st.session_state.search_query)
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
        cur.execute(
            """
            SELECT title, author FROM books
            WHERE uploaded_by=%s
            AND (LOWER(title) LIKE %s OR LOWER(COALESCE(author,'')) LIKE %s)
            ORDER BY upload_date DESC
            """,
            (st.session_state.username, q, q)
        )
    else:
        cur.execute(
            """
            SELECT title, author FROM books
            WHERE uploaded_by=%s
            ORDER BY upload_date DESC
            """,
            (st.session_state.username,)
        )

    books = cur.fetchall()
    cur.close()
    conn.close()

    if books:
        for b in books:
            st.markdown(f"- **{b[0]}** | {b[1] or 'N/A'}")
    else:
        st.info("No books uploaded yet.")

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

    cur.execute("SELECT COUNT(*) FROM summaries")
    total_summaries = cur.fetchone()[0]

    c1, c2, c3 = st.columns(3)
    c1.metric("👥 Total Users", total_users)
    c2.metric("📚 Total Books", total_books)
    c3.metric("🧠 Total Summaries", total_summaries)

    st.markdown("---")

    # ==================================================
    # ⚙️ ADMINISTRATIVE ACTIONS (TOGGLE BUTTONS)
    # ==================================================
    st.markdown("##  Administrative Actions")

    b1, b2 = st.columns(2)

    with b1:
        if st.button("👥 Registered Users"):
            if st.session_state.admin_view == "users":
                st.session_state.admin_view = None
            else:
                st.session_state.admin_view = "users"

    with b2:
        if st.button("📚 Review Books"):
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
    st.session_state.page = "register"
    st.rerun()