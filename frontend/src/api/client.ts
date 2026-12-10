export interface HouseholdMember {
  id: number;
  display_label: string;
  age_group: string;
  ui_preference: string;
  weekly_effort_points: number;
}

export interface SpaceZone {
  id: number;
  name: string;
  zone_type: string;
  floor_level: number;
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
}

export interface RecurringTask {
  id: number;
  zone_id: number;
  assigned_member_id: number | null;
  title: string;
  task_kind: string;
  cadence_days: number;
  effort_weight: number;
  status: string;
}

export interface BoardOverview {
  members: HouseholdMember[];
  zones: SpaceZone[];
  low_stock_items: InventoryItem[];
  active_tasks: RecurringTask[];
}

export async function fetchBoardOverview(): Promise<BoardOverview> {
  const res = await fetch("/api/overview");
  if (!res.ok) {
    throw new Error(`Failed to fetch board overview (${res.status})`);
  }
  return res.json();
}
