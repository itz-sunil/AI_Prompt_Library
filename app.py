
import streamlit as st
import sqlite3

# Page configuration
st.set_page_config(
    page_title="AI Prompt Library",
    page_icon="📚",
    layout="wide"
)

# Database connection
conn = sqlite3.connect("prompts.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS prompts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    prompt TEXT NOT NULL
)
""")
conn.commit()

# Custom CSS
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.title {
    text-align: center;
    color: #4338ca;
    font-size: 38px;
    font-weight: bold;
}
.subtitle {
    text-align: center;
    color: #64748b;
    font-size: 16px;
}
div.stButton > button {
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="title">AI Prompt Library</p>',
            unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Save, organize and reuse your AI prompts</p>',
    unsafe_allow_html=True
)

st.divider()

# Add new prompt
st.subheader("Add a New Prompt")

with st.form("prompt_form", clear_on_submit=True):
    title = st.text_input("Prompt Title")
    category = st.selectbox(
        "Category",
        ["Education", "Coding", "Content Writing",
         "Business", "Data Analysis", "Other"]
    )
    prompt_text = st.text_area("Enter Your Prompt")

    submitted = st.form_submit_button("Save Prompt")

    if submitted:
        if title.strip() and prompt_text.strip():
            cursor.execute(
                "INSERT INTO prompts (title, category, prompt) VALUES (?, ?, ?)",
                (title, category, prompt_text)
            )
            conn.commit()
            st.success("Prompt saved successfully!")
        else:
            st.warning("Please fill in all fields.")

st.divider()

# Search and filter
st.subheader("Explore Your Prompts")

search = st.text_input("Search prompts")
selected_category = st.selectbox(
    "Filter by Category",
    ["All", "Education", "Coding", "Content Writing",
     "Business", "Data Analysis", "Other"]
)

query = "SELECT id, title, category, prompt FROM prompts WHERE 1=1"
values = []

if search:
    query += " AND (title LIKE ? OR prompt LIKE ?)"
    values.extend([f"%{search}%", f"%{search}%"])

if selected_category != "All":
    query += " AND category = ?"
    values.append(selected_category)

query += " ORDER BY id DESC"

cursor.execute(query, values)
prompts = cursor.fetchall()

# Display prompts
if prompts:
    for prompt_id, title, category, prompt_text in prompts:
        with st.container(border=True):
            st.markdown(f"### {title}")
            st.caption(f"Category: {category}")
            st.write(prompt_text)

            col1, col2 = st.columns(2)

            with col1:
                st.code(prompt_text, language=None)

            with col2:
                if st.button("Delete", key=f"delete_{prompt_id}"):
                    cursor.execute(
                        "DELETE FROM prompts WHERE id = ?",
                        (prompt_id,)
                    )
                    conn.commit()
                    st.rerun()
else:
    st.info("No prompts found. Add your first prompt above.")

# Footer
st.divider()
st.caption("AI Prompt Library | Built with Python, Streamlit and SQLite")
