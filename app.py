import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import os
import requests
from PIL import Image
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

# -------------------
# PAGE
# -------------------

st.set_page_config(
    page_title="EduGenie",
    page_icon="📚",
    layout="wide"
)

# -------------------
# PDF
# -------------------

def create_pdf(text):

    filename = "generated_notes.pdf"

    doc = SimpleDocTemplate(
        filename
    )

    styles = getSampleStyleSheet()

    story = [
        Paragraph(
            text.replace(
                "\n",
                "<br/>"
            ),
            styles["BodyText"]
        )
    ]

    doc.build(story)

    return filename

# -------------------
# API
# -------------------

load_dotenv(
    override=True
)

api_key = os.environ.get(
    "GEMINI_API_KEY"
)

if not api_key:

    st.error(
        "API key missing in .env"
    )

    st.stop()

genai.configure(
    api_key=str(api_key).strip()
)
st.write(
    "Key loaded:",
    bool(api_key)
)

model = genai.GenerativeModel(
    "gemini-1.5-flash"
)

@st.cache_data
def ask_ai(text):

    return model.generate_content(
        text
    )

# -------------------
# SIDEBAR
# -------------------

with st.sidebar:

    st.title(
        "📚 EduGenie"
    )

    if st.button(
        "➕ New Chat"
    ):

        st.session_state.messages=[]

        st.rerun()

# -------------------
# CHAT MEMORY
# -------------------

if "messages" not in st.session_state:

    st.session_state.messages=[]

# -------------------
# UI
# -------------------

st.title(
    "📚 EduGenie"
)

subject = st.selectbox(
    "📘 Subject",
    [
        "General",
        "Java",
        "Python",
        "DBMS",
        "AI"
    ]
)

# -------------------
# SHOW OLD
# -------------------

for msg in st.session_state.messages:

    with st.chat_message(
        msg["role"]
    ):

        st.markdown(
            msg["content"]
        )

# -------------------
# INPUT
# -------------------

prompt = st.chat_input(
    "Ask anything..."
)

if prompt:

    st.session_state.messages.append(
        {
            "role":"user",
            "content":prompt
        }
    )

    with st.chat_message(
        "user"
    ):

        st.markdown(
            prompt
        )

    with st.chat_message(
        "assistant"
    ):

        try:

            with st.spinner(
                "Thinking..."
            ):

                image_mode = any(
                    x in prompt.lower()
                    for x in [
                        "generate image",
                        "draw",
                        "diagram"
                    ]
                )

                if image_mode:

                    url = (
                        "https://image.pollinations.ai/prompt/"
                        + prompt
                    )

                    r = requests.get(
                        url
                    )

                    img = Image.open(
                        BytesIO(
                            r.content
                        )
                    )

                    st.image(
                        img,
                        use_container_width=True
                    )

                    reply = (
                        "🖼️ Image generated"
                    )

                else:

                    pdf_mode = (
                        "pdf"
                        in prompt.lower()
                    )

                    if pdf_mode:

                        ai_prompt = f"""
Generate study notes.

Subject:
{subject}

Topic:
{prompt}

Do not explain PDF.
Generate actual content.
"""

                    else:

                        ai_prompt = f"""
Reply in same language.

Subject:
{subject}

Question:
{prompt}
"""

                    response = ask_ai(
                        ai_prompt
                    )

                    reply = (
                        response.text
                    )

                    st.markdown(
                        reply
                    )

                    if pdf_mode:

                        pdf = create_pdf(
                            reply
                        )

                        with open(
                            pdf,
                            "rb"
                        ) as f:

                            st.download_button(
                                "📄 Download PDF",
                                f,
                                file_name="StudyNotes.pdf"
                            )

        except Exception as e:

            st.error(
                str(e)
            )

            reply = (
                "⚠️ Request failed"
            )

    st.session_state.messages.append(
        {
            "role":"assistant",
            "content":reply
        }
    )