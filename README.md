# QueryPilot AI

QueryPilot AI is an **AI-powered Text-to-SQL chatbot** that allows users to interact with a MySQL database using natural language.

Instead of manually writing SQL queries, users can ask questions such as:

- "What is the total sales?"
- "What are the top 5 products by sales?"
- "Which region has the highest profit?"

The application uses **Google Gemini as the backend AI model** to understand the user's question and generate a MySQL query based on the database schema.

The generated query is validated and executed against the MySQL database. The returned result is then passed to Gemini to generate a simple, natural-language explanation for the user.

## Project Flow

User Question  
↓  
Streamlit Interface  
↓  
Google Gemini  
↓  
MySQL Query Generation  
↓  
SQL Safety Validation  
↓  
MySQL Database  
↓  
Query Result  
↓  
Google Gemini  
↓  
AI Explanation

## Technologies Used

- **Python** — Application logic
- **Streamlit** — Frontend and user interface
- **MySQL** — Database
- **Google Gemini** — Backend AI model
- **Pandas** — Handling SQL query results
- **python-dotenv** — Managing environment variables

## Project Structure

```text
QueryPilot-AI/
│
├── app.py
├── mysql_db.py
├── requirements.txt
├── README.md
└── QueryPilot.pdf
