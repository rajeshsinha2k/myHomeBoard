import { useEffect, useState } from "react";
import { AlertTriangle, CheckSquare, Home, Users } from "lucide-react";
import { BoardOverview, fetchBoardOverview } from "./api/client";

type UiMode = "standard" | "high_clarity";

export default function App() {
  const [uiMode, setUiMode] = useState<UiMode>("standard");
  const [board, setBoard] = useState<BoardOverview | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    document.documentElement.setAttribute("data-ui-mode", uiMode);
  }, [uiMode]);

  useEffect(() => {
    fetchBoardOverview()
      .then(setBoard)
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <div className="app-shell">
      <header className="top-bar">
        <div>
          <h1 style={{ margin: 0 }}>myHomeBoard</h1>
          <small>Local-First Household &amp; Shared Space Logistics</small>
        </div>
        <div className="mode-controls" role="group" aria-label="Interface Mode">
          <button
            type="button"
            className={uiMode === "standard" ? "active" : ""}
            onClick={() => setUiMode("standard")}
          >
            Standard Board
          </button>
          <button
            type="button"
            className={uiMode === "high_clarity" ? "active" : ""}
            onClick={() => setUiMode("high_clarity")}
          >
            High-Clarity Mode (Large Text)
          </button>
        </div>
      </header>

      {error && <p className="badge-warn">Backend connection error: {error}</p>}

      {!board && !error && <p>Loading local household board...</p>}

      {board && (
        <main className="grid-layout">
          <section className="card">
            <h2><Home size={20} /> Living Spaces ({board.zones.length})</h2>
            <ul className="list-clean">
              {board.zones.map((z) => (
                <li key={z.id} className="list-item">
                  <span>{z.name}</span>
                  <small>{z.zone_type} · Floor {z.floor_level}</small>
                </li>
              ))}
            </ul>
          </section>

          <section className="card">
            <h2><AlertTriangle size={20} /> Low-Stock Alerts ({board.low_stock_items.length})</h2>
            <ul className="list-clean">
              {board.low_stock_items.map((item) => (
                <li key={item.id} className="list-item">
                  <span>{item.name}</span>
                  <span className="badge-warn">
                    {item.quantity} / {item.min_threshold} {item.unit}
                  </span>
                </li>
              ))}
            </ul>
          </section>

          <section className="card">
            <h2><CheckSquare size={20} /> Scheduled Tasks ({board.active_tasks.length})</h2>
            <ul className="list-clean">
              {board.active_tasks.map((task) => (
                <li key={task.id} className="list-item">
                  <span>{task.title}</span>
                  <small>Every {task.cadence_days}d · {task.status}</small>
                </li>
              ))}
            </ul>
          </section>

          <section className="card">
            <h2><Users size={20} /> Household Members ({board.members.length})</h2>
            <ul className="list-clean">
              {board.members.map((m) => (
                <li key={m.id} className="list-item">
                  <span>{m.display_label} ({m.age_group})</span>
                  <small>{m.weekly_effort_points} pts</small>
                </li>
              ))}
            </ul>
          </section>
        </main>
      )}
    </div>
  );
}
