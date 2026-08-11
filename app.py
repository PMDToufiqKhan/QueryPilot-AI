# =========================
# app.py
# =========================

from dotenv import load_dotenv

load_dotenv()

import os
import streamlit as st
import google.generativeai as genai

from mysql_db import get_schema, read_sql_query


# ============================================================
# CONFIGURE GEMINI
# ============================================================

genai.configure(
    api_key=os.getenv("GOOGLE_API_KEY")
)


# ============================================================
# GEMINI SQL GENERATION
# ============================================================

def get_gemini_response(question, prompt):

    model = genai.GenerativeModel(
        "gemini-3.6-flash"
    )

    response = model.generate_content(
        [prompt, question]
    )

    return response.text.strip()


# ============================================================
# CLEAN GENERATED SQL
# ============================================================

def clean_sql(sql):

    sql = sql.strip()

    if sql.startswith("```sql"):
        sql = sql[6:]

    elif sql.startswith("```mysql"):
        sql = sql[8:]

    elif sql.startswith("```"):
        sql = sql[3:]

    if sql.endswith("```"):
        sql = sql[:-3]

    sql = sql.strip()

    if sql.lower().startswith("sql"):
        sql = sql[3:].strip()

    return sql


# ============================================================
# SQL SAFETY CHECK
# ============================================================

def is_safe_query(sql):

    sql_lower = sql.strip().lower()

    if not (
        sql_lower.startswith("select")
        or sql_lower.startswith("with")
    ):
        return False

    forbidden = [
        "insert ",
        "update ",
        "delete ",
        "drop ",
        "alter ",
        "truncate ",
        "create ",
        "replace ",
        "grant ",
        "revoke "
    ]

    for keyword in forbidden:

        if keyword in sql_lower:
            return False

    return True


# ============================================================
# GEMINI RESULT EXPLANATION
# ============================================================

def get_ai_explanation(
    question,
    sql_query,
    result
):

    model = genai.GenerativeModel(
        "gemini-3.6-flash"
    )

    explanation_prompt = f"""
You are a data analyst.

The user asked:

{question}

The SQL query generated was:

{sql_query}

The database returned this result:

{result}

Explain the result to the user in clear, simple language.

Rules:

1. Directly answer the user's original question.
2. Use only the information contained in the SQL result.
3. Do not invent or assume data.
4. If the result contains a single value, clearly explain
   what that value means.
5. If the result contains multiple rows, summarize the
   important findings.
6. Include relevant numbers from the result.
7. Do not explain the SQL syntax unless necessary.
8. Keep the explanation concise and easy to understand.
"""

    response = model.generate_content(
        explanation_prompt
    )

    return response.text.strip()


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="QueryPilot AI",
    page_icon="📊",
    layout="wide"
)

st.markdown(
    """
    <style>

    /* ==============================
       GLOBAL APP
       ============================== */

    .stApp {
        background: #111827;
        color: #F5F7FA;
    }

    .main {
        background: #111827;
    }

    /* ==============================
       HEADER
       ============================== */

    h1 {
        font-size: 42px !important;
        font-weight: 700 !important;
        letter-spacing: -1px;
        margin-bottom: 5px !important;
    }

    h2, h3 {
        color: #F5F7FA !important;
    }

    /* ==============================
       CAPTION
       ============================== */

    .stCaption {
        color: #8B93A7 !important;
        font-size: 16px !important;
    }

    /* ==============================
       INPUT LABEL
       ============================== */

    label {
        color: #D9DEEA !important;
        font-weight: 600 !important;
    }

    /* ==============================
       TEXT AREA
       ============================== */

    .stTextArea textarea {
        background-color: #171A22 !important;
        color: #F5F7FA !important;
        border: 1px solid #2A2F3B !important;
        border-radius: 12px !important;
        font-size: 16px !important;
        padding: 14px !important;
        min-height: 100px !important;
    }

    .stTextArea textarea:focus {
        border: 1px solid #7C5CFC !important;
        box-shadow: 0 0 0 1px #7C5CFC !important;
    }

    .stTextArea textarea::placeholder {
        color: #70788A !important;
    }

    /* ==============================
       BUTTON
       ============================== */

    .stButton > button {
        background: linear-gradient(
            135deg,
            #7C5CFC,
            #5B5FEF
        ) !important;

        color: white !important;
        border: none !important;
        border-radius: 10px !important;

        padding: 10px 24px !important;

        font-size: 16px !important;
        font-weight: 600 !important;

        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 25px rgba(124, 92, 252, 0.25);
    }

    /* ==============================
       CODE BLOCK
       ============================== */

    pre {
        background: #151821 !important;
        border: 1px solid #252A35 !important;
        border-radius: 12px !important;
    }

    code {
        font-size: 14px !important;
    }

    /* ==============================
       DATAFRAME
       ============================== */

    [data-testid="stDataFrame"] {
        border: 1px solid #272C38 !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }

    /* ==============================
       METRIC
       ============================== */

    [data-testid="stMetric"] {
        background: #151821;
        border: 1px solid #272C38;
        border-radius: 12px;
        padding: 20px;
    }

    [data-testid="stMetricLabel"] {
        color: #8B93A7 !important;
    }

    [data-testid="stMetricValue"] {
        color: #F5F7FA !important;
    }

    /* ==============================
       ALERTS
       ============================== */

    [data-testid="stAlert"] {
        border-radius: 10px !important;
    }

    /* ==============================
       DIVIDERS
       ============================== */

    hr {
        border-color: #252A35 !important;
    }

    /* ==============================
       HIDE STREAMLIT BRANDING
       ============================== */

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# HEADER
# ============================================================

st.header("QueryPilot AI")

st.caption(
    "Gemini-powered Text-to-SQL chatbot for MySQL"
)


# ============================================================
# GET MYSQL SCHEMA
# ============================================================

try:

    schema = get_schema()

except Exception as e:

    st.error(
        "Unable to connect to MySQL database."
    )

    st.exception(e)

    st.stop()


# ============================================================
# DYNAMIC GEMINI PROMPT
# ============================================================

prompt = f"""
You are an expert in converting natural language questions
into MySQL SQL queries.

The user will ask questions in natural language.

Your task is to generate a valid MySQL SQL query that answers
the user's question.

DATABASE SCHEMA:
{schema}

IMPORTANT RULES:

1. Use only tables and columns that exist in the schema above.

2. Do not invent table names or column names.

3. Use valid MySQL syntax.

4. Return ONLY the SQL query.

5. Do not use markdown code fences.

6. Do not write the word SQL before the query.

7. Do not provide explanations.

8. Do not generate INSERT, UPDATE, DELETE, DROP, ALTER,
   TRUNCATE, CREATE, REPLACE, GRANT, or REVOKE statements.

9. Generate read-only SELECT queries only.

10. Use appropriate JOIN conditions when information is
    required from multiple tables.

11. Use aggregation functions such as COUNT, SUM, AVG, MIN,
    and MAX when required.

12. Use GROUP BY and ORDER BY when required.

13. If the question asks for the top or highest values,
    use ORDER BY and LIMIT.

14. If the question asks for a percentage, calculate it
    using appropriate SQL expressions.

15. If a column contains spaces or reserved words, use
    backticks where necessary.

16. Do not assume relationships that are not supported
    by the schema.

17. Always produce one executable MySQL query.

Example:

Question:
How many orders are there?

SQL:
SELECT COUNT(*) FROM orders;

Question:
What is the total sales?

SQL:
SELECT SUM(sales) FROM orders;

Now convert the user's question into a MySQL query.
"""


# ============================================================
# USER INPUT
# ============================================================

question = st.text_area(
    "",
    key="input",
    placeholder="Ask a question about your data...",
    height=100
)

submit = st.button(
    "🚀 Ask the question",
    type="primary"
)


# ============================================================
# MAIN PIPELINE
# ============================================================

if submit:

    if not question.strip():

        st.warning(
            "Please enter a question."
        )

    else:

        try:

            # ------------------------------------------------
            # STEP 1: GENERATE SQL
            # ------------------------------------------------

            with st.spinner(
                "Generating SQL query..."
            ):

                response = get_gemini_response(
                    question,
                    prompt
                )

                response = clean_sql(
                    response
                )


            # ------------------------------------------------
            # STEP 2: CHECK SQL
            # ------------------------------------------------

            if not is_safe_query(response):

                st.error(
                    "The generated query was not a safe "
                    "read-only query."
                )

                st.stop()


            # ------------------------------------------------
            # STEP 3: EXECUTE SQL
            # ------------------------------------------------

            with st.spinner(
                "Executing query..."
            ):

                result = read_sql_query(
                    response
                )


            # ------------------------------------------------
            # STEP 4: GENERATE AI EXPLANATION
            # ------------------------------------------------

            with st.spinner(
                "Analyzing the result..."
            ):

                explanation = get_ai_explanation(
                    question,
                    response,
                    result
                )


            # =================================================
            # DISPLAY ORDER
            # =================================================

            # ------------------------------------------------
            # 1. AI EXPLANATION
            # ------------------------------------------------

            st.subheader(
                "🤖 AI Explanation"
            )

            st.write(
                explanation
            )


            # ------------------------------------------------
            # 2. GENERATED SQL
            # ------------------------------------------------

            st.subheader("🧠 Generated SQL")

            formatted_sql = response.strip()

            st.code(
                formatted_sql,
                language="sql"
            )


            # ------------------------------------------------
            # 3. SQL QUERY RESULT
            # ------------------------------------------------

            st.subheader(
                "📊 Query Result"
            )


            if result.empty:

                st.info(
                    "No records found."
                )


            elif (
                result.shape[0] == 1
                and result.shape[1] == 1
            ):

                column_name = result.columns[0]

                value = result.iloc[0, 0]

                st.metric(
                    label=str(column_name),
                    value=str(value)
                )


            else:

                st.dataframe(
                    result,
                    use_container_width=True,
                    hide_index=True
                )


        except Exception as e:

            st.error(
                "An error occurred while processing "
                "your question."
            )

            st.exception(e)