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

You'll use two terminals: one for the backend and one for the frontend.

**1. Get the code**

Open a terminal in the folder where you want the project, then run:

```
git clone https://github.com/707kitcat/412project-vgsales.git
cd 412project-vgsales
```

Run all of the following commands from inside this `412project-vgsales` folder.

**2. Load the database**

If you already have a database named `vgsales`, remove it first with `dropdb -U postgres vgsales`.

```
createdb -U postgres vgsales
psql -U postgres -d vgsales -f dump.sql
```

Each command asks for your PostgreSQL password. When it's done, you should see lines like `COPY 11493` and `COPY 66372`, which means all the data loaded.

**3. Start the backend (terminal 1)**

Install the Python packages:

```
pip install flask flask-cors psycopg2-binary google-genai python-dotenv
```

Create a file named `.env` in the `412project-vgsales` folder (on Windows, `notepad .env` works) containing:

```
GEMINI_API_KEY=your-gemini-key
DB_PASSWORD=your-postgres-password
```

Then start the server:

```
python main.py
```

You should see `Running on http://127.0.0.1:5000`. Leave this terminal open.

**4. Start the website (terminal 2)**

Open a second terminal, go to the `412project-vgsales` folder, and run:

```
cd frontend
npm install
npm run dev
```

You should see `Local: http://localhost:5173/`.

**5. Try it out**

Open http://localhost:5173 in a fresh browser, and start asking questions or click one of the example questions to get started.