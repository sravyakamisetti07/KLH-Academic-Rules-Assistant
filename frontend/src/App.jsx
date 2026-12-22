
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hello! I'm your KLH Academic Rules Assistant. Ask me anything about the Y25 B.Tech academic regulations.",
    },
  ]);
  const [loading, setLoading] = useState(false);

  const suggestions = [
    "What is the minimum attendance required?",
    "What is the minimum CGPA required to graduate?",
    "Can I change my branch after the second semester?",
    "What are the rules for supplementary examinations?",
  ];

  // Fix escaped Markdown symbols from the AI response
  const normalizeMarkdown = (text) => {
    return text
      .replace(/\\\*\\\*/g, "**")
      .replace(/\\\*/g, "*");
  };

  const sendQuestion = async (text) => {
    const currentQuestion = text.trim();

    if (!currentQuestion || loading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", text: currentQuestion },
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: currentQuestion }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
      }

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer,
          sources: data.source_pages,
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: `Sorry, I couldn't process your question. ${error.message}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">K</div>
          <div>
            <h2>KLH Academic Assistant</h2>
            <span>Y25 B.Tech Regulations</span>
          </div>
        </div>
        <div className="status">
          <span className="status-dot"></span>
          AI Assistant Online
        </div>
      </header>

      <main className="main">
        <section className="welcome">
          <div className="welcome-icon">✦</div>
          <p className="eyebrow">YOUR ACADEMIC COMPANION</p>
          <h1>Academic rules,<br />made <span>simple.</span></h1>
          <p className="subtitle">
            Get clear answers about KLH academic regulations.
            Ask questions naturally and find the relevant source pages.
          </p>
        </section>

        <section className="chat">
          <div className="chat-heading">
            <div>
              <h3>Ask your question</h3>
              <p>Answers grounded in the official regulations PDF</p>
            </div>
            <span className="ai-label">✦ POWERED BY AI</span>
          </div>

          <div className="messages">
            {messages.map((message, index) => (
              <div className={`message-row ${message.role}`} key={index}>
                {message.role === "assistant" && (
                  <div className="avatar">K</div>
                )}

                <div className="message-content">
                  <div className="bubble">
                    {message.role === "assistant" ? (
                      <ReactMarkdown>
                        {normalizeMarkdown(message.text)}
                      </ReactMarkdown>
                    ) : (
                      message.text
                    )}
                  </div>

                  {message.sources?.length > 0 && (
                    <div className="sources">
                      <strong>Source pages</strong>
                      {message.sources.map((page) => (
                        <span key={page}>Page {page}</span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="message-row assistant">
                <div className="avatar">K</div>
                <div className="bubble typing">Thinking...</div>
              </div>
            )}
          </div>

          <div className="suggestions">
            <p>TRY ASKING</p>
            <div className="suggestion-list">
              {suggestions.map((item) => (
                <button
                  key={item}
                  onClick={() => sendQuestion(item)}
                  disabled={loading}
                >
                  {item} <span>↗</span>
                </button>
              ))}
            </div>
          </div>

          <form
            className="input-area"
            onSubmit={(e) => {
              e.preventDefault();
              sendQuestion(question);
            }}
          >
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask about attendance, credits, exams..."
              disabled={loading}
            />
            <button type="submit" disabled={loading || !question.trim()}>
              ↑
            </button>
          </form>

          <p className="disclaimer">
            AI-generated responses based on KLH Y25 B.Tech regulations.
            Always verify important decisions with the university.
          </p>
        </section>
      </main>

      <footer>
        <span>KLH ACADEMIC RULES ASSISTANT</span>
        <span>Built with React · FastAPI · Gemini</span>
      </footer>
    </div>
  );
}

export default App;
