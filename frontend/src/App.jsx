import { useState } from "react";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const examples = [
    "What are the top 10 best-selling video games of all time?",
    "Compare video game sales in Japan and Europe.",
    "How many games are in the dataset?",
    "Which publisher has the highest total sales?",
    "Which genre has the highest sales in North America?",
  ];

  const askAgent = async (questionToAsk = question) => {
    if (!questionToAsk.trim()) return;

    setQuestion(questionToAsk);
    setLoading(true);
    setError("");
    setAnswer("");

    try {
      const response = await fetch("http://localhost:5000/api/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: questionToAsk,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Unable to contact the agent.");
      }

      setAnswer(data.answer);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    askAgent();
  };

  return (
    <div className="app">
      <header className="header">
        <div>
          <h1>VIDEO GAME SALES AI</h1>
          <p>LLM-Powered Video Game Sales Database</p>
        </div>

        <div className="database-status">
          <span className="status-dot"></span>
          PostgreSQL
        </div>
      </header>

      <main className="main">
        <section className="hero">
          <span className="eyebrow">DATABASE AGENT</span>

          <h2>Ask questions about video game sales</h2>

          <p>
            Explore games, publishers, platforms, genres, regions,
            and sales using natural language.
          </p>

          <form className="question-form" onSubmit={handleSubmit}>
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask the database a question..."
              disabled={loading}
            />

            <button type="submit" disabled={loading || !question.trim()}>
              {loading ? "Searching..." : "Ask Agent"}
            </button>
          </form>
        </section>

        <section className="examples">
          <h3>Try an example</h3>

          <div className="example-grid">
            {examples.map((example) => (
              <button
                key={example}
                className="example-button"
                onClick={() => askAgent(example)}
                disabled={loading}
              >
                {example}
              </button>
            ))}
          </div>
        </section>

        {(loading || answer || error) && (
          <section className="response-card">
            <div className="response-header">
              <div>
                <span className="eyebrow">AGENT RESPONSE</span>
                <h3>Database Results</h3>
              </div>

              {!loading && !error && (
                <span className="verified">✓ Query completed</span>
              )}
            </div>

            {loading && (
              <div className="loading">
                <div className="spinner"></div>
                <div>
                  <strong>Analyzing your question...</strong>
                  <p>
                    The agent is selecting tools and querying PostgreSQL.
                  </p>
                </div>
              </div>
            )}

            {error && <div className="error">{error}</div>}

            {answer && <div className="answer">{answer}</div>}
          </section>
        )}

        <section className="architecture">
          <h3>How it works</h3>

          <div className="architecture-flow">
            <div>User</div>
            <span>→</span>
            <div>LLM Agent</div>
            <span>→</span>
            <div>Database Tools</div>
            <span>→</span>
            <div>PostgreSQL</div>
            <span>→</span>
            <div>Verified Result</div>
          </div>
        </section>
      </main>

      <footer>
        VIDEO GAME SALES AI • LLM-Agent-Powered Database Application
      </footer>
    </div>
  );
}

export default App;
