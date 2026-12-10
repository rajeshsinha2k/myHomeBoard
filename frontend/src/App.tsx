import { FormEvent, useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  ClipboardList,
  History,
  Home,
  Minus,
  Package,
  Plus,
  Trash2,
  Users,
} from "lucide-react";
import { api, BoardOverview } from "./api/client";

type UiMode = "standard" | "high_clarity" | "visual_kids";

export default function App() {
  const [uiMode, setUiMode] = useState<UiMode>("standard");
  const [activeActor, setActiveActor] = useState<string>("Mummy");
  const [selectedZoneId, setSelectedZoneId] = useState<number | "all">("all");
  const [showLowStockOnly, setShowLowStockOnly] = useState<boolean>(false);
  const [board, setBoard] = useState<BoardOverview | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Add Item Form State
  const [newItemName, setNewItemName] = useState("");
  const [newItemZone, setNewItemZone] = useState<number>(1);
  const [newItemQty, setNewItemQty] = useState("2");
  const [newItemMin, setNewItemMin] = useState("1");
  const [newItemUnit, setNewItemUnit] = useState("units");

  // Add Task Form State
  const [newTaskTitle, setNewTaskTitle] = useState("");
  const [newTaskZone, setNewTaskZone] = useState<number>(1);
  const [newTaskMember, setNewTaskMember] = useState<string>("");
  const [newTaskKind, setNewTaskKind] = useState<"chore" | "maintenance">("chore");
  const [newTaskCadence, setNewTaskCadence] = useState("7");
  const [newTaskWeight, setNewTaskWeight] = useState("2");

  // Add Zone Form State
  const [newZoneName, setNewZoneName] = useState("");
  const [newZoneType, setNewZoneType] = useState("room");
  const [newZoneFloor, setNewZoneFloor] = useState("1");

  const refreshBoard = async () => {
    try {
      const data = await api.getOverview();
      setBoard(data);
      if (data.zones.length > 0 && !data.zones.some((z) => z.id === newItemZone)) {
        setNewItemZone(data.zones[0].id);
        setNewTaskZone(data.zones[0].id);
      }
      setError(null);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  useEffect(() => {
    document.documentElement.setAttribute("data-ui-mode", uiMode);
  }, [uiMode]);

  useEffect(() => {
    refreshBoard();
  }, []);

  const handleAdjustItem = async (itemId: number, delta: number) => {
    try {
      await api.adjustItem(itemId, delta, activeActor);
      await refreshBoard();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleDeleteItem = async (itemId: number) => {
    try {
      await api.deleteItem(itemId);
      await refreshBoard();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleAddItem = async (e: FormEvent) => {
    e.preventDefault();
    if (!newItemName.trim()) return;
    try {
      await api.createItem({
        zone_id: Number(newItemZone),
        name: newItemName,
        category: "household",
        quantity: Number(newItemQty) || 0,
        min_threshold: Number(newItemMin) || 0,
        unit: newItemUnit || "units",
        notes: "",
      });
      setNewItemName("");
      await refreshBoard();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleCompleteTask = async (taskId: number, assignedMemberId: number | null) => {
    if (!board) return;
    const actorObj = board.members.find((m) => m.display_label === activeActor);
    const completerId = actorObj ? actorObj.id : assignedMemberId;
    try {
      await api.completeTask(taskId, completerId);
      await refreshBoard();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleReassignTask = async (taskId: number, memberIdStr: string) => {
    try {
      await api.reassignTask(taskId, memberIdStr ? Number(memberIdStr) : null);
      await refreshBoard();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleAddTask = async (e: FormEvent) => {
    e.preventDefault();
    if (!newTaskTitle.trim()) return;
    try {
      await api.createTask({
        zone_id: Number(newTaskZone),
        assigned_member_id: newTaskMember ? Number(newTaskMember) : null,
        title: newTaskTitle,
        task_kind: newTaskKind,
        cadence_days: Number(newTaskCadence) || 7,
        effort_weight: Number(newTaskWeight) || 2,
        min_age_group: "child",
      });
      setNewTaskTitle("");
      await refreshBoard();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleAddZone = async (e: FormEvent) => {
    e.preventDefault();
    if (!newZoneName.trim()) return;
    try {
      await api.createZone({
        name: newZoneName,
        zone_type: newZoneType,
        floor_level: Number(newZoneFloor) || 1,
        description: "Shared household zone",
      });
      setNewZoneName("");
      await refreshBoard();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  if (!board && !error) {
    return <div className="app-shell">Loading local household board...</div>;
  }

  const zoneMap = new Map(board?.zones.map((z) => [z.id, z.name]) ?? []);
  const memberMap = new Map(board?.members.map((m) => [m.id, m.display_label]) ?? []);

  const filteredItems = (board?.items ?? []).filter((item) => {
    if (selectedZoneId !== "all" && item.zone_id !== selectedZoneId) return false;
    if (showLowStockOnly && item.quantity > item.min_threshold) return false;
    return true;
  });

  const filteredTasks = (board?.tasks ?? []).filter((task) => {
    if (selectedZoneId !== "all" && task.zone_id !== selectedZoneId) return false;
    return true;
  });

  return (
    <div className="app-shell">
      <header className="top-bar">
        <div>
          <h1 style={{ margin: 0 }}>myHomeBoard</h1>
          <small>Local-First Household &amp; Shared Space Logistics</small>
        </div>

        <div className="controls-row">
          <label style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem", fontWeight: 600 }}>
            Active Member:
            <select value={activeActor} onChange={(e) => setActiveActor(e.target.value)}>
              {(board?.members ?? []).map((m) => (
                <option key={m.id} value={m.display_label}>
                  {m.display_label} ({m.age_group})
                </option>
              ))}
            </select>
          </label>

          <button
            type="button"
            className={uiMode === "standard" ? "active" : ""}
            onClick={() => setUiMode("standard")}
          >
            Standard
          </button>
          <button
            type="button"
            className={uiMode === "high_clarity" ? "active" : ""}
            onClick={() => setUiMode("high_clarity")}
          >
            High-Clarity (Large Text)
          </button>
          <button
            type="button"
            className={uiMode === "visual_kids" ? "active" : ""}
            onClick={() => setUiMode("visual_kids")}
          >
            Kids Visual Board
          </button>
        </div>
      </header>

      {error && (
        <div className="card" style={{ borderColor: "var(--warn)", marginBottom: "1rem" }}>
          <strong style={{ color: "var(--warn)" }}>Notice: {error}</strong>
        </div>
      )}

      {board && (
        <>
          <nav className="zone-strip" aria-label="Filter by Living Space">
            <button
              type="button"
              className={selectedZoneId === "all" ? "active" : ""}
              onClick={() => setSelectedZoneId("all")}
            >
              All Spaces ({board.zones.length})
            </button>
            {board.zones.map((z) => (
              <button
                key={z.id}
                type="button"
                className={selectedZoneId === z.id ? "active" : ""}
                onClick={() => setSelectedZoneId(z.id)}
              >
                {z.name} (F{z.floor_level})
              </button>
            ))}
          </nav>

          <main className="grid-main">
            {/* 1. Living Spaces & Floor Overview */}
            <section className="card">
              <h2>
                <span style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem" }}>
                  <Home size={20} /> Living Spaces
                </span>
                <span className="pill">{board.zones.length} zones</span>
              </h2>

              <svg className="floor-preview" viewBox="0 0 480 510" role="img" aria-label="Household zone layout">
                {board.zones.map((z) => {
                  const isSelected = selectedZoneId === z.id;
                  return (
                    <g
                      key={z.id}
                      style={{ cursor: "pointer" }}
                      onClick={() => setSelectedZoneId(isSelected ? "all" : z.id)}
                    >
                      <rect
                        x={z.pos_x}
                        y={z.pos_y}
                        width={z.width}
                        height={z.height}
                        rx={8}
                        fill={isSelected ? "var(--accent-soft)" : "#ffffff"}
                        stroke={isSelected ? "var(--accent)" : "#94a3b8"}
                        strokeWidth={isSelected ? 3 : 2}
                      />
                      <text x={z.pos_x + 10} y={z.pos_y + 24} fontSize="13" fontWeight="700" fill="#0f172a">
                        {z.name}
                      </text>
                      <text x={z.pos_x + 10} y={z.pos_y + 44} fontSize="11" fill="#475569">
                        Floor {z.floor_level} · {z.zone_type}
                      </text>
                    </g>
                  );
                })}
              </svg>

              <form className="inline-form" onSubmit={handleAddZone}>
                <strong>Add Living Space / Storage Zone</strong>
                <input
                  placeholder="Zone name (e.g., Guest Closet)"
                  value={newZoneName}
                  onChange={(e) => setNewZoneName(e.target.value)}
                />
                <div className="inline-form-row">
                  <select value={newZoneType} onChange={(e) => setNewZoneType(e.target.value)}>
                    <option value="room">Room</option>
                    <option value="pantry">Pantry</option>
                    <option value="utility">Utility</option>
                    <option value="storage">Storage</option>
                  </select>
                  <input
                    type="number"
                    min={0}
                    max={10}
                    value={newZoneFloor}
                    onChange={(e) => setNewZoneFloor(e.target.value)}
                    placeholder="Floor"
                  />
                </div>
                <button type="submit" className="primary">
                  <Plus size={16} /> Add Zone
                </button>
              </form>
            </section>

            {/* 2. Shared Inventory & Thresholds */}
            <section className="card">
              <h2>
                <span style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem" }}>
                  <Package size={20} /> Shared Inventory
                </span>
                <button
                  type="button"
                  className={`small ${showLowStockOnly ? "active" : ""}`}
                  onClick={() => setShowLowStockOnly(!showLowStockOnly)}
                >
                  <AlertTriangle size={14} /> Low Stock ({board.low_stock_items.length})
                </button>
              </h2>

              <ul className="list-clean">
                {filteredItems.map((item) => {
                  const isLow = item.quantity <= item.min_threshold;
                  return (
                    <li key={item.id} className="list-item">
                      <div className="item-row-top">
                        <strong>{item.name}</strong>
                        <span className={`pill ${isLow ? "pill-warn" : ""}`}>
                          {item.quantity} / {item.min_threshold} {item.unit}
                        </span>
                      </div>
                      <div className="item-row-top">
                        <small>{zoneMap.get(item.zone_id) || "Space"}</small>
                        <div className="item-actions">
                          <button
                            type="button"
                            className="small"
                            aria-label={`Use 1 ${item.name}`}
                            onClick={() => handleAdjustItem(item.id, -1)}
                          >
                            <Minus size={14} /> 1
                          </button>
                          <button
                            type="button"
                            className="small"
                            aria-label={`Restock 1 ${item.name}`}
                            onClick={() => handleAdjustItem(item.id, 1)}
                          >
                            <Plus size={14} /> 1
                          </button>
                          <button
                            type="button"
                            className="small"
                            aria-label={`Remove ${item.name}`}
                            onClick={() => handleDeleteItem(item.id)}
                          >
                            <Trash2 size={14} />
                          </button>
                        </div>
                      </div>
                    </li>
                  );
                })}
              </ul>

              <form className="inline-form" onSubmit={handleAddItem}>
                <strong>Add Supply Item</strong>
                <input
                  placeholder="Item name (e.g., Rice Bag)"
                  value={newItemName}
                  onChange={(e) => setNewItemName(e.target.value)}
                />
                <div className="inline-form-row">
                  <select value={newItemZone} onChange={(e) => setNewItemZone(Number(e.target.value))}>
                    {board.zones.map((z) => (
                      <option key={z.id} value={z.id}>
                        {z.name}
                      </option>
                    ))}
                  </select>
                  <input
                    placeholder="Unit (kg, units, liters)"
                    value={newItemUnit}
                    onChange={(e) => setNewItemUnit(e.target.value)}
                  />
                </div>
                <div className="inline-form-row">
                  <input
                    type="number"
                    step="0.5"
                    min="0"
                    placeholder="Current Qty"
                    value={newItemQty}
                    onChange={(e) => setNewItemQty(e.target.value)}
                  />
                  <input
                    type="number"
                    step="0.5"
                    min="0"
                    placeholder="Min Alert Level"
                    value={newItemMin}
                    onChange={(e) => setNewItemMin(e.target.value)}
                  />
                </div>
                <button type="submit" className="primary">
                  <Plus size={16} /> Add Item
                </button>
              </form>
            </section>

            {/* 3. Chores & Home Maintenance */}
            <section className="card">
              <h2>
                <span style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem" }}>
                  <ClipboardList size={20} /> Chores &amp; Upkeep
                </span>
                <span className="pill">{filteredTasks.length} tasks</span>
              </h2>

              <ul className="list-clean">
                {filteredTasks.map((task) => (
                  <li key={task.id} className="list-item">
                    <div className="item-row-top">
                      <strong>{task.title}</strong>
                      <span className={`pill ${task.status === "done" ? "pill-done" : ""}`}>
                        {task.status} · {task.effort_weight} pts
                      </span>
                    </div>
                    <div className="item-row-top">
                      <small>
                        {zoneMap.get(task.zone_id)} · Every {task.cadence_days}d ({task.task_kind})
                      </small>
                    </div>
                    <div className="item-actions">
                      <select
                        aria-label={`Assign ${task.title}`}
                        value={task.assigned_member_id ?? ""}
                        onChange={(e) => handleReassignTask(task.id, e.target.value)}
                      >
                        <option value="">Unassigned</option>
                        {board.members.map((m) => (
                          <option key={m.id} value={m.id}>
                            {m.display_label}
                          </option>
                        ))}
                      </select>

                      {task.status !== "done" && (
                        <button
                          type="button"
                          className="small primary"
                          onClick={() => handleCompleteTask(task.id, task.assigned_member_id)}
                        >
                          <CheckCircle2 size={14} /> Mark Done
                        </button>
                      )}
                    </div>
                  </li>
                ))}
              </ul>

              <form className="inline-form" onSubmit={handleAddTask}>
                <strong>Schedule Chore or Maintenance</strong>
                <input
                  placeholder="Task title (e.g., Clean Kitchen Exhaust)"
                  value={newTaskTitle}
                  onChange={(e) => setNewTaskTitle(e.target.value)}
                />
                <div className="inline-form-row">
                  <select value={newTaskZone} onChange={(e) => setNewTaskZone(Number(e.target.value))}>
                    {board.zones.map((z) => (
                      <option key={z.id} value={z.id}>
                        {z.name}
                      </option>
                    ))}
                  </select>
                  <select value={newTaskMember} onChange={(e) => setNewTaskMember(e.target.value)}>
                    <option value="">Assign later</option>
                    {board.members.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.display_label}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="inline-form-row">
                  <select
                    value={newTaskKind}
                    onChange={(e) => setNewTaskKind(e.target.value as "chore" | "maintenance")}
                  >
                    <option value="chore">Routine Chore</option>
                    <option value="maintenance">Home Maintenance</option>
                  </select>
                  <input
                    type="number"
                    min="1"
                    max="365"
                    placeholder="Every N days"
                    value={newTaskCadence}
                    onChange={(e) => setNewTaskCadence(e.target.value)}
                  />
                </div>
                <button type="submit" className="primary">
                  <Plus size={16} /> Add Task
                </button>
              </form>
            </section>

            {/* 4. Household Members & Activity Feed */}
            <section className="card">
              <h2>
                <span style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem" }}>
                  <Users size={20} /> Household Effort Balance
                </span>
              </h2>
              <ul className="list-clean" style={{ marginBottom: "1rem" }}>
                {board.members.map((m) => (
                  <li key={m.id} className="list-item">
                    <div className="item-row-top">
                      <strong>
                        {m.display_label} <small>({m.age_group})</small>
                      </strong>
                      <span className="pill">{m.weekly_effort_points} weekly pts</span>
                    </div>
                  </li>
                ))}
              </ul>

              <h2>
                <span style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem" }}>
                  <History size={20} /> Recent Household Activity
                </span>
              </h2>
              <ul className="list-clean">
                {board.recent_logs.slice(0, 6).map((log) => (
                  <li key={log.id} className="list-item">
                    <small>
                      <strong>{log.actor_label}:</strong> {log.action_summary}
                    </small>
                  </li>
                ))}
              </ul>
            </section>
          </main>
        </>
      )}
    </div>
  );
}
