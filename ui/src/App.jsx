import { useState } from "react";
import "./App.css";

const API_URL = "/api";

function App() {
  const [goal, setGoal] = useState("");
  const [userId, setUserId] = useState("admin_user");
  const [result, setResult] = useState(null);
  const [pendingActions, setPendingActions] = useState([]);
  const [usage, setUsage] = useState(null);
  const [audit, setAudit] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  async function runAgent(event) {
    event.preventDefault();

    if (!goal.trim()) {
      setMessage("Please enter a business goal.");
      return;
    }

    setLoading(true);
    setMessage("");
    setResult(null);
    setAudit(null);

    try {
      const response = await fetch(`${API_URL}/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ goal, user_id: userId }),
      });

      const data = await response.json();
      setResult(data);

      if (!response.ok) {
        setMessage(data.detail || data.answer || "Agent request failed.");
      }

      await loadPendingActions();
      await loadUsage();
    } catch {
      setMessage("Cannot connect to backend. Check FastAPI server.");
    } finally {
      setLoading(false);
    }
  }

  async function loadPendingActions() {
    try {
      const response = await fetch(`${API_URL}/pending-actions`);
      const data = await response.json();

      if (response.ok) {
        setPendingActions(data.pending_actions || []);
      }
    } catch {
      setMessage("Unable to load pending actions.");
    }
  }

  async function reviewAction(actionId, decision) {
    try {
      const response = await fetch(
        `${API_URL}/${decision}/${actionId}`,
        { method: "POST" }
      );

      const data = await response.json();

      if (!response.ok) {
        setMessage(data.detail || "Action review failed.");
        return;
      }

      setMessage(data.message || "Action processed successfully.");
      await loadPendingActions();
    } catch {
      setMessage("Unable to process approval request.");
    }
  }

  async function loadUsage() {
    try {
      const response = await fetch(
        `${API_URL}/usage?user_id=${encodeURIComponent(userId)}`
      );

      const data = await response.json();

      if (response.ok) {
        setUsage(data.usage);
      }
    } catch {
      setMessage("Unable to load usage information.");
    }
  }

  async function loadAudit() {
    if (!result?.run_id) {
      setMessage("Run the agent first to view its audit trail.");
      return;
    }

    try {
      const response = await fetch(
        `${API_URL}/runs/${result.run_id}`
      );

      const data = await response.json();

      if (!response.ok) {
        setMessage(data.detail || "Audit trail not found.");
        return;
      }

      setAudit(data);
    } catch {
      setMessage("Unable to load audit trail.");
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">E</div>
          <div>
            <h2>EnterpriseOps</h2>
            <span>AI PLATFORM</span>
          </div>
        </div>

        <nav>
          <a className="active" href="#dashboard">Dashboard</a>
          <a href="#agent">AI Agent</a>
          <a href="#approvals">Approvals</a>
          <a href="#audit">Audit Trail</a>
          <a href="#usage">Cost Control</a>
        </nav>

        <div className="sidebar-footer">
          <span className="online-dot"></span>
          Backend connection
          <strong>127.0.0.1:8000</strong>
        </div>
      </aside>

      <main className="main-content" id="dashboard">
        <header className="topbar">
          <div>
            <h1>Business Operations Dashboard</h1>
            <p>Manage your enterprise AI agent activities.</p>
          </div>
          <span className="version">VERSION 1.0.0</span>
        </header>

        <section className="stats-grid">
          <div className="stat-card">
            <span>Agent Status</span>
            <h2>Ready</h2>
            <small>Available for requests</small>
          </div>

          <div className="stat-card">
            <span>Pending Approvals</span>
            <h2>{pendingActions.length}</h2>
            <small>Awaiting human review</small>
          </div>

          <div className="stat-card">
            <span>Runs This Hour</span>
            <h2>{usage?.runs_this_hour ?? "--"}</h2>
            <small>Maximum: {usage?.maximum_runs_per_hour ?? "--"}</small>
          </div>

          <div className="stat-card">
            <span>Remaining Runs</span>
            <h2>{usage?.remaining_runs ?? "--"}</h2>
            <small>Hourly execution capacity</small>
          </div>
        </section>

        <section className="panel" id="agent">
          <div className="section-heading">
            <div>
              <h2>AI Agent Execution</h2>
              <p>Enter a business goal to start the AI agent.</p>
            </div>
          </div>

          <form onSubmit={runAgent}>
            <label>Business Goal</label>
            <textarea
              value={goal}
              onChange={(event) => setGoal(event.target.value)}
              placeholder="Example: What are the total sales for March?"
              rows="4"
              maxLength="2000"
            />

            <label>User ID</label>
            <input
              value={userId}
              onChange={(event) => setUserId(event.target.value)}
              maxLength="100"
              required
            />

            <button className="primary-button" disabled={loading}>
              {loading ? "Executing..." : "Run AI Agent"}
            </button>
          </form>

          {message && <div className="message">{message}</div>}

          {result && (
            <div className="result-box">
              <h3>Execution Result</h3>
              <p><strong>Status:</strong> {result.status}</p>
              <p><strong>Run ID:</strong> {result.run_id}</p>
              <p><strong>Answer:</strong></p>
              <pre>{result.answer}</pre>
              <p><strong>Tokens Used:</strong> {result.tokens_used}</p>

              {result.steps?.length > 0 && (
                <>
                  <h4>Agent Steps</h4>
                  {result.steps.map((step, index) => (
                    <div className="step-item" key={index}>
                      <strong>Step {step.step}</strong>
                      <p>{step.thought}</p>
                      <p>{step.observation}</p>
                    </div>
                  ))}
                </>
              )}

              <button className="secondary-button" onClick={loadAudit}>
                View Audit Trail
              </button>
            </div>
          )}
        </section>

        <section className="panel" id="approvals">
          <div className="section-heading">
            <div>
              <h2>Human Approval Center</h2>
              <p>Review sensitive actions before execution.</p>
            </div>

            <button
              className="secondary-button"
              onClick={loadPendingActions}
            >
              Refresh
            </button>
          </div>

          {pendingActions.length === 0 ? (
            <p className="empty-state">No pending approvals.</p>
          ) : (
            pendingActions.map((action) => (
              <div className="approval-card" key={action.id}>
                <h3>Action #{action.id}</h3>
                <p><strong>Tool:</strong> {action.tool_name}</p>
                <p><strong>Status:</strong> {action.status}</p>

                <pre>
                  {JSON.stringify(action.action_input, null, 2)}
                </pre>

                <div className="button-group">
                  <button
                    className="approve-button"
                    onClick={() => reviewAction(action.id, "approve")}
                  >
                    Approve
                  </button>

                  <button
                    className="reject-button"
                    onClick={() => reviewAction(action.id, "reject")}
                  >
                    Reject
                  </button>
                </div>
              </div>
            ))
          )}
        </section>

        <section className="panel" id="audit">
          <h2>Audit Trail</h2>
          <p>Review recorded agent execution activities.</p>

          {audit ? (
            <div className="result-box">
              <p><strong>Run ID:</strong> {audit.run_id}</p>
              <p><strong>Total Steps:</strong> {audit.total_steps}</p>

              {audit.audit_trail.map((item) => (
                <div className="step-item" key={item.id}>
                  <strong>Step {item.step} — {item.status}</strong>
                  <p>{item.thought}</p>
                  <p>{item.observation}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="empty-state">
              Execute an agent request and select View Audit Trail.
            </p>
          )}
        </section>

        <section className="panel" id="usage">
          <div className="section-heading">
            <div>
              <h2>Cost Control & Usage</h2>
              <p>Monitor hourly agent execution limits.</p>
            </div>

            <button className="secondary-button" onClick={loadUsage}>
              Refresh Usage
            </button>
          </div>

          {usage ? (
            <div className="usage-details">
              <p>
                Runs completed:
                <strong>{usage.runs_this_hour}</strong>
              </p>
              <p>
                Maximum allowed:
                <strong>{usage.maximum_runs_per_hour}</strong>
              </p>
              <p>
                Remaining runs:
                <strong>{usage.remaining_runs}</strong>
              </p>
            </div>
          ) : (
            <p className="empty-state">
              Click Refresh Usage to load usage information.
            </p>
          )}
        </section>

        <footer>
          EnterpriseOps AI · Enterprise Business Operations Agent · 1.0.0
        </footer>
      </main>
    </div>
  );
}

export default App;