import { useState } from "react";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const examples = [
    "What are the top 10 best-selling video games worldwide?",
    "Which video game genre has the highest global sales?",
    "Which platform has the most video game sales?",
    "Which publisher has the highest sales in North America?",
    "Compare video game sales in Japan and Europe.",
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
        <span className="header-title">Video Game Sales Intelligence Application</span>
      </header>

      <main className="main">
      <section className="card">
        <h2>What do you want to know?</h2>
        <p className="subtitle">
          Ask about video game sales by title, platform, genre, publisher, region, or release year.
        </p>
        <form className="question-form" onSubmit={handleSubmit}>
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about video game sales..."
            disabled={loading}
          />
          <button type="submit" disabled={loading || !question.trim()}>
            {loading ? "Searching..." : "Ask"}
          </button>
        </form>
     
        <p className="examples-label">Try an example</p>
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
        <section className="card">
          <h2>Your Results</h2>
          {loading && <p className="loading">Loading...</p>}
          {error && <p className="error">{error}</p>}
          {answer && <div className="answer">{answer}</div>}
        </section>
      )}
      </main>
    </div>
  )
}

export default App;