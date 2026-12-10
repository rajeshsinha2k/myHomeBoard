export interface HouseholdMember {
  id: number;
  display_label: string;
  age_group: string;
  ui_preference: string;
  weekly_effort_points: number;
  is_active: boolean;
}

export interface SpaceZone {
  id: number;
  name: string;
  zone_type: string;
  floor_level: number;
  description: string;
  pos_x: number;
  pos_y: number;
  width: number;
  height: number;
}

export interface InventoryItem {
  id: number;
  zone_id: number;
  name: string;
  category: string;
  quantity: number;
  min_threshold: number;
  unit: string;
  notes: string;
}

export interface RecurringTask {
  id: number;
  zone_id: number;
  assigned_member_id: number | null;
  title: string;
  task_kind: string;
  cadence_days: number;
  effort_weight: number;
  min_age_group: string;
  status: string;
}

export interface ActivityLog {
  id: number;
  actor_label: string;
  action_summary: string;
  created_at: string;
}

export interface BoardOverview {
  members: HouseholdMember[];
  zones: SpaceZone[];
  items: InventoryItem[];
  low_stock_items: InventoryItem[];
  tasks: RecurringTask[];
  recent_logs: ActivityLog[];
}

async function requestJson<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const errBody = await res.json().catch(() => ({}));
    throw new Error(errBody.detail || `Request failed (${res.status})`);
  }
  if (res.status === 204) {
    return undefined as T;
  }
  return res.json();
}

export const api = {
  getOverview: () => requestJson<BoardOverview>("/api/overview"),
  createZone: (payload: { name: string; zone_type: string; floor_level: number; description: string }) =>
    requestJson<SpaceZone>("/api/zones", { method: "POST", body: JSON.stringify(payload) }),
  createItem: (payload: {
    zone_id: number;
    name: string;
    category: string;
    quantity: number;
    min_threshold: number;
    unit: string;
    notes: string;
  }) => requestJson<InventoryItem>("/api/items", { method: "POST", body: JSON.stringify(payload) }),
  adjustItem: (itemId: number, delta: number, actor_label: string) =>
    requestJson<InventoryItem>(`/api/items/${itemId}/adjust`, {
      method: "PATCH",
      body: JSON.stringify({ delta, actor_label }),
    }),
  deleteItem: (itemId: number) => requestJson<void>(`/api/items/${itemId}`, { method: "DELETE" }),
  createTask: (payload: {
    zone_id: number;
    assigned_member_id: number | null;
    title: string;
    task_kind: string;
    cadence_days: number;
    effort_weight: number;
    min_age_group: string;
  }) => requestJson<RecurringTask>("/api/tasks", { method: "POST", body: JSON.stringify(payload) }),
  completeTask: (taskId: number, completed_by_member_id: number | null) =>
    requestJson<RecurringTask>(`/api/tasks/${taskId}/complete`, {
      method: "POST",
      body: JSON.stringify({ completed_by_member_id }),
    }),
  reassignTask: (taskId: number, assigned_member_id: number | null) =>
    requestJson<RecurringTask>(`/api/tasks/${taskId}/reassign`, {
      method: "PATCH",
      body: JSON.stringify({ assigned_member_id }),
    }),
};
