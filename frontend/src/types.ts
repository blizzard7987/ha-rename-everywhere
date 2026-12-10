// The parts of Home Assistant's frontend object this page uses.

export interface HassEntityState {
  entity_id: string;
  state: string;
  attributes: { friendly_name?: string; [key: string]: unknown };
}

export interface RegistryEntity {
  entity_id: string;
  name?: string | null;
  area_id?: string | null;
  device_id?: string | null;
  platform?: string;
  hidden?: boolean;
}

export interface HomeAssistant {
  states: Record<string, HassEntityState>;
  entities: Record<string, RegistryEntity>;
  devices: Record<string, { name?: string | null; name_by_user?: string | null; area_id?: string | null }>;
  areas: Record<string, { name: string }>;
  panels: Record<string, { title?: string | null; url_path?: string }>;
  language: string;
  locale?: { language: string };
  callWS<T>(message: Record<string, unknown>): Promise<T>;
}

// What the integration's actions return.

export type Confidence = "certain" | "likely" | "uncertain";

export interface Finding {
  index: number;
  line?: number;
  column?: number;
  where?: "value" | "key" | "text" | "comment";
  path?: string[];
  in_key?: boolean;
  old: string;
  new: string;
  confidence: Confidence;
  snippet: string;
  offset: number;
}

export interface Warning {
  entity_id: string;
  line: number;
  kind: string;
  snippet: string;
}

export interface Source {
  name: string;
  kind: "file" | "dashboard" | "helper" | "energy" | "person";
  /** The name a helper, a person or a dashboard was given. Empty for the rest. */
  title: string;
  findings: Finding[];
  warnings: Warning[];
  action_calls: number;
}

/** A setting of another integration that holds an old ID. It is never changed. */
export interface Notice {
  kind: "integration" | "area" | "assistant";
  domain: string;
  integration: string;
  title: string;
  entity_ids: string[];
  places: number;
}

/** A helper, the energy settings or a person. */
export interface SettingRef {
  name: string;
  kind: "helper" | "energy" | "person";
  title: string;
}

export interface Problem {
  code: string;
  entity_id: string;
  detail: string;
}

export interface Preview {
  plan_id: string;
  ok: boolean;
  /** The entities carry their new IDs already, only the places are left. */
  already_renamed: boolean;
  renames: Record<string, string>;
  problems: Problem[];
  summary: {
    places: number;
    certain: number;
    likely: number;
    uncertain: number;
    warnings: number;
    action_calls: number;
    sources: number;
    notices: number;
  };
  sources: Source[];
  notices: Notice[];
  skipped_files: string[];
  dashboards_readable: boolean;
}

export interface ApplyResult {
  job_id: string;
  status: string;
  already_renamed: boolean;
  places_changed: number;
  places_left: number;
  verified: boolean | null;
  warnings: number;
  files_changed: string[];
  dashboards_changed: string[];
  settings_changed: SettingRef[];
  /** The settings the integration wrote itself. Home Assistant followed in the rest. */
  settings_written: string[];
  notices_left: Notice[] | null;
  entities_renamed: [string, string][];
  reload: "ok" | "failed" | "skipped";
  reload_failed: string[];
  restart_recommended: boolean;
}

export interface UndoResult {
  job_id: string;
  status: string;
  files_restored: string[];
  dashboards_restored: string[];
  settings_restored: SettingRef[];
  entities_not_restored: [string, string][];
  reload: "ok" | "failed" | "skipped";
  reload_failed: string[];
  restart_recommended: boolean;
}

export interface Job {
  job_id: string;
  created: string | null;
  status: "in_progress" | "done" | "rolled_back" | "undone";
  renames: Record<string, string>;
  /** Home Assistant stopped in the middle of this run. */
  interrupted?: boolean;
  places: number;
  files: string[];
  dashboards: string[];
  settings: SettingRef[];
}

/** Entities renamed elsewhere in Home Assistant whose old IDs are still in use. */
export interface PendingBatch {
  id: string;
  created: string;
  renames: Record<string, string>;
  places: Record<string, number>;
}

/** What a search-and-replace rule makes of the entity IDs. */
export interface Suggestion {
  renames: Record<string, string>;
  matches: number;
  truncated: boolean;
  invalid: { entity_id: string; new: string }[];
}

/** An entity ID that is used somewhere and belongs to no entity. */
export interface Orphan {
  entity_id: string;
  places: number;
  sources: Pick<Source, "name" | "kind" | "title" | "findings">[];
}

export interface OrphanReport {
  orphans: Orphan[];
  summary: { entities: number; places: number };
  skipped_files: string[];
  dashboards_readable: boolean;
}

export interface ActionError {
  code?: string;
  message?: string;
  translation_key?: string;
}
