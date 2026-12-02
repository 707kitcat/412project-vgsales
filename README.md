# Video Game Sales Intelligence Application

**CSE412 Final Project, Group22**

Leonard Chavez, Kimberly Tarango Felix, and Daniel Berg

If you ever wanted to know which video game has sold the most copies, or whether North America buys more games than Japan, our app can tell you. Just type your question in plain English, and a Gemini AI agent finds the answer by querying our PostgreSQL database of real sales data.

![App screenshot](frontend/public/readme_app.png)

## What you can ask

You can ask about video game sales by title, platform, genre, publisher, region, or release year. For example:

- **Rankings:** "What are the top 10 best-selling video games worldwide?"
- **Filters:** "Which platform sold the most games in 2004?"
- **Comparisons:** "Compare video game sales in Japan and Europe."
- **Game details:** "Who published Tetris?"

Our data doesn't include ratings, reviews, or prices, so questions about those or anything unrelated to video game sales get an out-of-scope message.

## Getting it running

You'll need PostgreSQL, Python 3, Node.js, and a free Gemini API key from https://aistudio.google.com.

**1. Load the database**

```
createdb -U postgres vgsales
psql -U postgres -d vgsales -f dump.sql
```

**2. Start the backend**

```
pip install flask flask-cors psycopg2-binary google-genai python-dotenv
```

Create a .env file in the main folder with your own key and password:

```
GEMINI_API_KEY=your-gemini-key
DB_PASSWORD=your-postgres-password
```

Then start the server:

```
python main.py
```

**3. Start the website** (in a second terminal)

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in a fresh browser and start asking questions.