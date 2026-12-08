import os
import json
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="🧠"
)

st.title("AI Quiz Generator v2.0")
st.write("Generate intelligent quizzes on any topic.")
st.caption("Developed by Sarfraz Rasheed")
st.divider()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("GROQ_API_KEY not found. Add it to your .env file.")
    st.stop()

client = Groq(api_key=api_key)

topic = st.text_input(
    "Enter quiz topic",
    placeholder="Example: Artificial Intelligence"
)

num_questions = st.slider(
    "Number of questions",
    min_value=1,
    max_value=10,
    value=5
)

difficulty = st.selectbox(
    "Difficulty",
    ["Easy", "Medium", "Hard"]
)

if st.button("Generate Quiz"):

    if not topic:
        st.warning("Please enter a topic.")
        st.stop()

    prompt = f"""
Generate {num_questions} multiple choice quiz questions about "{topic}".

Difficulty: {difficulty}

Each question must have exactly 4 options.

Return ONLY valid JSON in this exact format:

[
    {{
        "question": "Question text",
        "options": [
            "Option A",
            "Option B",
            "Option C",
            "Option D"
        ],
        "answer": "Correct option text"
    }}
]

Do not include markdown.
Do not include ```json.
Do not include explanations.
"""

    try:

        with st.spinner("Generating quiz..."):

            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an AI quiz generator."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7
            )

        content = response.choices[0].message.content.strip()

        # Remove possible markdown formatting
        content = content.replace("```json", "").replace("```", "").strip()

        quiz = json.loads(content)

        st.session_state.quiz = quiz
        st.session_state.answers = {}

    except json.JSONDecodeError:
        st.error("AI returned invalid JSON. Please try again.")

    except Exception as e:
        st.error(f"Error: {e}")


# Display Quiz
if "quiz" in st.session_state:

    st.subheader("Quiz")

    quiz = st.session_state.quiz

    for index, item in enumerate(quiz):

        st.write(f"### {index + 1}. {item['question']}")

        answer = st.radio(
            "Select your answer:",
            item["options"],
            key=f"question_{index}",
            index=None
        )

        st.session_state.answers[index] = answer

    if st.button("Submit Quiz"):

        score = 0

        st.divider()

        for index, item in enumerate(quiz):

            selected = st.session_state.answers.get(index)

            if selected == item["answer"]:
                score += 1
                st.success(
                    f"Question {index + 1}: Correct"
                )
            else:
                st.error(
                    f"Question {index + 1}: Wrong — Correct answer: {item['answer']}"
                )

        st.subheader(
            f"Score: {score}/{len(quiz)}"
        )