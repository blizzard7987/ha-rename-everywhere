import { LitElement, html, nothing, type PropertyValues, type TemplateResult } from "lit";
import { customElement, property, state } from "lit/decorators.js";

import { languageCode, translator, type Translate } from "./i18n";
import { MARK_SHAPES } from "./mark";
import { styles } from "./styles";
import type {
  ActionError,
  ApplyResult,
  Finding,
  HomeAssistant,
  Job,
  Notice,
  OrphanReport,
  PendingBatch,
  Preview,
  Problem,
  Source,
  Suggestion,
  UndoResult,
} from "./types";

const DOMAIN = "rename_everywhere";
const VISIBLE_PER_GROUP = 5;
const VISIBLE_RENAMES = 5;
// The list scrolls. More than this is quicker to find by typing than by scrolling.
const MAX_OPTIONS = 60;
const OBJECT_ID = /^(?!_)[a-z0-9_]+(?<!_)$/;

type View = "form" | "preview" | "result";
type Busy = "" | "search" | "follow" | "apply" | "undo" | "orphans";
/** What the first step is for: one entity, many by a rule, or references to none. */
type Mode = "single" | "rule" | "orphans";

interface Option {
  id: string;
  name: string;
  area?: string;
}

/** Turn a name into the form Home Assistant uses for IDs. */
function slug(text: string): string {
  return text
    .toLowerCase()
    .replace(/ß/g, "ss")
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "");
}

const COFFEE_URL = "https://buymeacoffee.com/blizzard7987";

const iconArrow = html`<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"></path><path d="M13 6l6 6-6 6"></path></svg>`;
const iconCheck = html`<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--re-good)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5 9-10"></path></svg>`;
const iconWarn = html`<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l9 16H3z"></path><path d="M12 10v4"></path><path d="M12 17h.01"></path></svg>`;

@customElement("rename-everywhere-panel")
export class RenameEverywherePanel extends LitElement {
  static styles = styles;

  @property({ attribute: false }) hass!: HomeAssistant;
  @property({ type: Boolean, reflect: true }) narrow = false;

  @state() private _view: View = "form";
  @state() private _busy: Busy = "";
  @state() private _error = "";
  @state() private _notice = "";

  @state() private _query = "";
  @state() private _open = false;
  @state() private _active = 0;
  @state() private _entityId = "";
  @state() private _objectId = "";

  @state() private _preview?: Preview;
  @state() private _checked: Record<string, Set<number>> = {};
  @state() private _expanded = new Set<string>();

  @state() private _result?: ApplyResult;
  @state() private _jobs: Job[] = [];
  @state() private _pending: PendingBatch[] = [];
  @state() private _confirmUndo = "";
  @state() private _conflictJob = "";

  @state() private _mode: Mode = "single";
  @state() private _find = "";
  @state() private _replace = "";
  @state() private _regex = false;
  @state() private _suggestion?: Suggestion;
  @state() private _ruleError = "";
  @state() private _orphans?: OrphanReport;
  /** The missing ID that is being given to an entity. */
  @state() private _orphan = "";
  private _suggestTimer?: number;
  private _suggestCount = 0;

  private _loaded = false;

  private get _language(): string {
    return languageCode(this.hass?.locale?.language ?? this.hass?.language);
  }

  private get _t(): Translate {
    return translator(this._language);
  }

  /** Home Assistant hands over a new `hass` on every state change. Only the first matters here. */
  protected shouldUpdate(changed: PropertyValues): boolean {
    if (changed.size === 1 && changed.has("hass")) {
      const before = changed.get("hass") as HomeAssistant | undefined;
      return (
        !before ||
        languageCode(before.locale?.language ?? before.language) !== this._language
      );
    }
    return true;
  }

  protected updated(changed: PropertyValues): void {
    if (!this._loaded && this.hass) {
      this._loaded = true;
      void this._loadHistory();
      void this._loadPending();
    }
    if (changed.has("_active")) {
      // Keep the entry the arrow keys moved to inside the visible part of the list.
      this.renderRoot.querySelector(".options button.active")?.scrollIntoView({ block: "nearest" });
    }
  }

  // ------------------------------------------------------------------ data

  private async _action<T>(service: string, data: Record<string, unknown> = {}): Promise<T> {
    const answer = await this.hass.callWS<{ response: T }>({
      type: "call_service",
      domain: DOMAIN,
      service,
      service_data: data,
      return_response: true,
    });
    return answer.response;
  }

  private _fail(err: unknown): void {
    const error = err as ActionError;
    this._error = error?.message ?? String(err);
  }

  private async _loadHistory(): Promise<void> {
    try {
      this._jobs = (await this._action<{ jobs: Job[] }>("history")).jobs;
    } catch {
      this._jobs = [];
    }
  }

  /** Entities renamed elsewhere whose old IDs are still in use. Asking searches again. */
  private async _loadPending(): Promise<void> {
    try {
      this._pending = (await this._action<{ batches: PendingBatch[] }>("pending")).batches;
    } catch {
      this._pending = [];
    }
  }

  private _name(entityId: string): string {
    return (
      this.hass.states[entityId]?.attributes.friendly_name ??
      this.hass.entities[entityId]?.name ??
      entityId
    );
  }

  private _place(entityId: string): { area: string; device: string } {
    const entry = this.hass.entities[entityId];
    const device = entry?.device_id ? this.hass.devices[entry.device_id] : undefined;
    const areaId = entry?.area_id ?? device?.area_id;
    return {
      area: (areaId && this.hass.areas[areaId]?.name) || "",
      device: device?.name_by_user ?? device?.name ?? "",
    };
  }

  /** The entities that match what was typed: name, ID and area all count. */
  private _options(): { shown: Option[]; total: number } {
    const words = this._query.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const found: Option[] = [];
    // An orphan can only be given to an entity of its own domain.
    const domain = this._orphan ? `${this._orphan.split(".")[0]}.` : "";
    for (const id of Object.keys(this.hass.entities)) {
      if (domain && !id.startsWith(domain)) continue;
      const name = this._name(id);
      const area = this._place(id).area;
      const haystack = `${name} ${id} ${area}`.toLowerCase();
      if (words.every((word) => haystack.includes(word))) {
        found.push({ id, name, area });
      }
    }
    const first = words[0] ?? "";
    const rank = (option: Option) =>
      first && (option.name.toLowerCase().startsWith(first) || option.id.includes(`.${first}`))
        ? 0
        : 1;
    found.sort(
      (a, b) => rank(a) - rank(b) || a.name.localeCompare(b.name) || a.id.localeCompare(b.id),
    );
    return { shown: found.slice(0, MAX_OPTIONS), total: found.length };
  }

  private get _domain(): string {
    return this._entityId.split(".")[0] ?? "";
  }

  private get _newId(): string {
    return `${this._domain}.${this._objectId}`;
  }

  private _taken(entityId: string): boolean {
    return entityId in this.hass.states || entityId in this.hass.entities;
  }

  private _check(): { ok: boolean; text: string } {
    const t = this._t;
    if (!this._objectId) return { ok: false, text: t("id_empty") };
    if (!OBJECT_ID.test(this._objectId)) return { ok: false, text: t("id_invalid") };
    if (this._newId === this._entityId) return { ok: false, text: t("id_same") };
    if (this._taken(this._newId)) return { ok: false, text: t("id_taken") };
    return { ok: true, text: t("id_ok") };
  }

  private _suggestions(): string[] {
    const { area, device } = this._place(this._entityId);
    const name = slug(this._name(this._entityId));
    const areaSlug = slug(area);
    const candidates = [
      areaSlug && !name.startsWith(areaSlug) ? `${areaSlug}_${name}` : name,
      name,
      areaSlug && device ? `${areaSlug}_${slug(device)}` : "",
    ];
    const current = this._entityId.split(".")[1];
    return [...new Set(candidates)]
      .filter(
        (candidate) =>
          candidate &&
          candidate !== current &&
          OBJECT_ID.test(candidate) &&
          !this._taken(`${this._domain}.${candidate}`),
      )
      .slice(0, 3);
  }

  // --------------------------------------------------------------- actions

  private _pick(option: Option): void {
    if (this._orphan) {
      void this._assign(option.id);
      return;
    }
    this._entityId = option.id;
    this._objectId = option.id.split(".")[1] ?? "";
    this._query = "";
    this._open = false;
    this._error = "";
    this._notice = "";
    void this.updateComplete.then(() => {
      const input = this.renderRoot.querySelector<HTMLInputElement>("#new-id");
      input?.focus();
      input?.select();
    });
  }

  private _unpick(): void {
    this._entityId = "";
    this._objectId = "";
    void this.updateComplete.then(() =>
      this.renderRoot.querySelector<HTMLInputElement>("#entity")?.focus(),
    );
  }

  private _queryKey(event: KeyboardEvent, options: Option[]): void {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      this._open = true;
      this._active = Math.min(this._active + 1, options.length - 1);
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      this._active = Math.max(this._active - 1, 0);
    } else if (event.key === "Enter" && this._open && options[this._active]) {
      event.preventDefault();
      this._pick(options[this._active]);
    } else if (event.key === "Escape") {
      this._open = false;
    }
  }

  private async _search(event?: Event): Promise<void> {
    event?.preventDefault();
    if (this._busy || !this._check().ok) return;
    await this._showPreview("search", {
      entity_id: this._entityId,
      new_entity_id: this._newId,
    });
  }

  /** Preview the places of everything that was renamed elsewhere. */
  private async _followUp(): Promise<void> {
    if (this._busy || !this._pending.length) return;
    const renames: Record<string, string> = {};
    for (const batch of this._pending) Object.assign(renames, batch.renames);
    await this._showPreview("follow", { renames, already_renamed: true });
  }

  // -------------------------------------------------- rules and orphans

  private _setMode(mode: Mode): void {
    this._mode = mode;
    this._error = "";
    this._notice = "";
    this._orphan = "";
    this._entityId = "";
    this._objectId = "";
    this._query = "";
    if (mode === "orphans") void this._loadOrphans();
  }

  /** Ask what the rule makes of the entities, a moment after the last keystroke. */
  private _ruleChanged(): void {
    window.clearTimeout(this._suggestTimer);
    this._suggestTimer = window.setTimeout(() => void this._suggest(), 300);
  }

  private async _suggest(): Promise<void> {
    const asked = ++this._suggestCount;
    if (!this._find) {
      this._suggestion = undefined;
      this._ruleError = "";
      return;
    }
    try {
      const suggestion = await this._action<Suggestion>("suggest", {
        find: this._find,
        replace: this._replace,
        regex: this._regex,
      });
      if (asked !== this._suggestCount) return;
      this._suggestion = suggestion;
      this._ruleError = "";
    } catch (err) {
      if (asked !== this._suggestCount) return;
      this._suggestion = undefined;
      this._ruleError = (err as ActionError)?.message ?? String(err);
    }
  }

  private async _searchRule(event?: Event): Promise<void> {
    event?.preventDefault();
    const renames = this._suggestion?.renames ?? {};
    if (this._busy || !Object.keys(renames).length) return;
    await this._showPreview("search", { renames });
  }

  private async _loadOrphans(): Promise<void> {
    if (this._busy) return;
    this._busy = "orphans";
    this._error = "";
    try {
      this._orphans = await this._action<OrphanReport>("orphans");
    } catch (err) {
      this._fail(err);
    } finally {
      this._busy = "";
    }
  }

  /** Every place that names the orphan gets the ID of the entity that is meant. */
  private async _assign(entityId: string): Promise<void> {
    const orphan = this._orphan;
    this._open = false;
    this._query = "";
    await this._showPreview("follow", { renames: { [orphan]: entityId }, already_renamed: true });
  }

  private async _showPreview(busy: Busy, data: Record<string, unknown>): Promise<void> {
    this._busy = busy;
    this._error = "";
    this._notice = "";
    try {
      const preview = await this._action<Preview>("preview", data);
      const checked: Record<string, Set<number>> = {};
      for (const source of preview.sources) {
        checked[source.name] = new Set(
          source.findings.filter((f) => f.confidence !== "uncertain").map((f) => f.index),
        );
      }
      this._preview = preview;
      this._checked = checked;
      this._expanded = new Set();
      this._view = "preview";
      window.scrollTo({ top: 0 });
    } catch (err) {
      this._fail(err);
    } finally {
      this._busy = "";
    }
  }

  private _toggle(source: Source, finding: Finding, on: boolean): void {
    const set = new Set(this._checked[source.name]);
    if (on) set.add(finding.index);
    else set.delete(finding.index);
    this._checked = { ...this._checked, [source.name]: set };
  }

  private _toggleAll(source: Source, on: boolean): void {
    this._checked = {
      ...this._checked,
      [source.name]: new Set(on ? source.findings.map((f) => f.index) : []),
    };
  }

  private _expand(source: Source): void {
    const expanded = new Set(this._expanded);
    if (expanded.has(source.name)) expanded.delete(source.name);
    else expanded.add(source.name);
    this._expanded = expanded;
  }

  private get _selected(): number {
    return Object.values(this._checked).reduce((sum, set) => sum + set.size, 0);
  }

  private async _apply(): Promise<void> {
    const preview = this._preview;
    if (this._busy || !preview?.ok) return;
    this._busy = "apply";
    this._error = "";
    const skip: Record<string, number[]> = {};
    let includeUncertain = false;
    for (const source of preview.sources) {
      const on = this._checked[source.name] ?? new Set<number>();
      const off = source.findings.filter((f) => !on.has(f.index)).map((f) => f.index);
      if (off.length) skip[source.name] = off;
      if (source.findings.some((f) => f.confidence === "uncertain" && on.has(f.index))) {
        includeUncertain = true;
      }
    }
    try {
      this._result = await this._action<ApplyResult>("apply", {
        plan_id: preview.plan_id,
        include_uncertain: includeUncertain,
        skip,
      });
      this._view = "result";
      window.scrollTo({ top: 0 });
      void this._loadHistory();
      void this._loadPending();
    } catch (err) {
      this._fail(err);
    } finally {
      this._busy = "";
    }
  }

  private async _undo(jobId: string, force = false): Promise<void> {
    if (this._busy) return;
    this._busy = "undo";
    this._error = "";
    this._notice = "";
    this._confirmUndo = "";
    try {
      const result = await this._action<UndoResult>("undo", { job_id: jobId, force });
      this._conflictJob = "";
      this._notice = this._t("undo_done");
      if (result.restart_recommended) {
        this._error = this._t("bad_reload", { list: result.reload_failed.join(", ") });
      }
      this._restart();
    } catch (err) {
      this._fail(err);
      this._conflictJob = (err as ActionError)?.translation_key === "undo_conflict" ? jobId : "";
    } finally {
      this._busy = "";
      void this._loadHistory();
      void this._loadPending();
    }
  }

  private _restart(): void {
    this._view = "form";
    this._preview = undefined;
    this._result = undefined;
    this._entityId = "";
    this._objectId = "";
    this._query = "";
    this._mode = "single";
    this._orphan = "";
    this._orphans = undefined;
    this._find = "";
    this._replace = "";
    this._suggestion = undefined;
    this._ruleError = "";
  }

  private _another(): void {
    this._error = "";
    this._notice = "";
    this._restart();
  }

  // ---------------------------------------------------------------- render

  protected render(): TemplateResult {
    if (!this.hass) return html``;
    const t = this._t;
    return html`
      <header class="bar">
        <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
        <svg
          class="mark"
          aria-hidden="true"
          width="26"
          height="26"
          viewBox="0 0 256 256"
          .innerHTML=${MARK_SHAPES}
        ></svg>
        <div class="name">${t("title")}</div>
      </header>
      <main class=${this._view === "preview" ? "" : "padded"}>
        ${this._view === "form"
          ? this._renderForm()
          : this._view === "preview"
            ? this._renderPreview()
            : this._renderResult()}
      </main>
    `;
  }

  private _renderMessages(): TemplateResult {
    const t = this._t;
    return html`
      <div class="live" aria-live="polite">
        ${this._notice
          ? html`<div class="note good" role="status">
              <div class="body"><span>${this._notice}</span></div>
            </div>`
          : nothing}
      </div>
      <div class="live" aria-live="assertive">
        ${this._error
          ? html`<div class="note error" role="alert">
              ${iconWarn}
              <div class="body">
                <strong>${t("error_heading")}</strong>
                <span>${this._error}</span>
                ${this._conflictJob
                  ? html`<span>${t("undo_force_hint")}</span>
                      <div class="actions" style="justify-content:flex-start">
                        <button
                          type="button"
                          class="btn"
                          ?disabled=${!!this._busy}
                          @click=${() => this._undo(this._conflictJob, true)}
                        >
                          ${t("undo_force")}
                        </button>
                      </div>`
                  : nothing}
              </div>
            </div>`
          : nothing}
      </div>
    `;
  }

  private _renderForm(): TemplateResult {
    const t = this._t;
    const heading =
      this._mode === "rule"
        ? t("rule_heading")
        : this._mode === "orphans"
          ? this._orphan
            ? t("orphans_assign_heading", { id: this._orphan })
            : t("orphans_heading")
          : t("form_heading");
    return html`
      <div class="head">
        <div class="step">${t("step", { n: 1 })} · ${t("step_rename")}</div>
        <h1>${heading}</h1>
      </div>
      ${this._renderMessages()} ${this._renderInterrupted()} ${this._renderPending()}
      <div class="columns">
        <div class="main-column">
          ${this._mode === "rule"
            ? html`<form class="card form" @submit=${this._searchRule}>${this._renderRule()}</form>`
            : this._mode === "orphans"
              ? this._orphan
                ? html`<div class="card form">
                    ${this._renderPicker()}
                    <div class="actions">
                      <button type="button" class="btn" @click=${() => (this._orphan = "")}>
                        ${t("orphans_cancel")}
                      </button>
                    </div>
                  </div>`
                : this._renderOrphans()
              : html`<form class="card form" @submit=${this._search}>
                  ${this._entityId ? this._renderPicked() : this._renderPicker()}
                </form>`}
          <div class="tools">
            ${this._mode !== "single"
              ? html`<button type="button" class="link" @click=${() => this._setMode("single")}>
                  ${t("tool_single")}
                </button>`
              : nothing}
            ${this._mode !== "rule"
              ? html`<button type="button" class="link" @click=${() => this._setMode("rule")}>
                  ${t("tool_rule")}
                </button>`
              : nothing}
            ${this._mode !== "orphans"
              ? html`<button type="button" class="link" @click=${() => this._setMode("orphans")}>
                  ${t("tool_orphans")}
                </button>`
              : nothing}
          </div>
        </div>
        ${this._renderRecent()}
      </div>
    `;
  }

  /** A run that Home Assistant stopped in the middle of. */
  private _renderInterrupted(): TemplateResult | typeof nothing {
    const t = this._t;
    const jobs = this._jobs.filter((job) => job.status === "in_progress");
    if (!jobs.length) return nothing;
    return html`${jobs.map(
      (job) =>
        html`<div class="note error" role="alert">
          ${iconWarn}
          <div class="body">
            <strong>${t("interrupted_heading")}</strong>
            <span>${t("interrupted_text")}</span>
            <ul class="mono">
              ${Object.entries(job.renames)
                .slice(0, VISIBLE_RENAMES)
                .map(([oldId, newId]) => html`<li>${oldId} → ${newId}</li>`)}
            </ul>
            <span class="muted">${this._when(job)}</span>
            <div class="actions" style="justify-content:flex-start">
              <button
                type="button"
                class="btn primary"
                ?disabled=${!!this._busy}
                @click=${() => this._undo(job.job_id)}
              >
                ${this._busy === "undo" ? t("undoing") : t("interrupted_undo")}
              </button>
            </div>
          </div>
        </div>`,
    )}`;
  }

  private _renderRule(): TemplateResult {
    const t = this._t;
    const suggestion = this._suggestion;
    const pairs = Object.entries(suggestion?.renames ?? {});
    return html`
      <div class="field">
        <label class="name" for="rule-find">${t("rule_find")}</label>
        <input
          id="rule-find"
          type="text"
          autocomplete="off"
          autocapitalize="none"
          spellcheck="false"
          aria-describedby="rule-find-hint"
          .value=${this._find}
          @input=${(event: InputEvent) => {
            this._find = (event.target as HTMLInputElement).value;
            this._ruleChanged();
          }}
        />
        <span id="rule-find-hint" class="muted">${t("rule_find_hint")}</span>
      </div>
      <div class="field">
        <label class="name" for="rule-replace">${t("rule_replace")}</label>
        <input
          id="rule-replace"
          type="text"
          autocomplete="off"
          autocapitalize="none"
          spellcheck="false"
          aria-describedby="rule-replace-hint"
          .value=${this._replace}
          @input=${(event: InputEvent) => {
            this._replace = (event.target as HTMLInputElement).value;
            this._ruleChanged();
          }}
        />
        <span id="rule-replace-hint" class="muted">${t("rule_replace_hint")}</span>
      </div>
      <label class="check">
        <input
          type="checkbox"
          .checked=${this._regex}
          @change=${(event: Event) => {
            this._regex = (event.target as HTMLInputElement).checked;
            this._ruleChanged();
          }}
        />
        <span>${t("rule_regex")}</span>
      </label>
      <div class="live" aria-live="polite">
        ${this._ruleError
          ? html`<span class="hint bad">${this._ruleError}</span>`
          : suggestion
            ? html`<div class="field">
                <strong>
                  ${pairs.length === 0
                    ? t("rule_none")
                    : suggestion.matches === 1
                      ? t("rule_count_1")
                      : t("rule_count_n", { n: suggestion.matches })}
                </strong>
                ${pairs.length
                  ? html`<ul class="pairs mono">
                      ${pairs
                        .slice(0, MAX_OPTIONS)
                        .map(
                          ([oldId, newId]) =>
                            html`<li><span class="muted">${oldId} →</span> ${newId}</li>`,
                        )}
                      ${pairs.length > MAX_OPTIONS
                        ? html`<li class="muted">
                            ${t("more_renames", { n: pairs.length - MAX_OPTIONS })}
                          </li>`
                        : nothing}
                    </ul>`
                  : nothing}
                ${suggestion.truncated
                  ? html`<span class="hint bad">${t("rule_truncated", { n: pairs.length })}</span>`
                  : nothing}
                ${suggestion.invalid.length
                  ? html`<span class="muted">
                      ${t("rule_invalid", {
                        list: suggestion.invalid
                          .slice(0, 5)
                          .map((entry) => entry.entity_id)
                          .join(", "),
                      })}
                    </span>`
                  : nothing}
              </div>`
            : nothing}
      </div>
      <div class="actions">
        <button type="submit" class="btn primary" ?disabled=${!pairs.length || !!this._busy}>
          ${this._busy === "search" ? t("searching") : t("search")}
        </button>
      </div>
    `;
  }

  private _renderOrphans(): TemplateResult {
    const t = this._t;
    const report = this._orphans;
    return html`
      <section class="card" aria-label=${t("orphans_title")}>
        <div class="card-title">
          <span>${t("orphans_title")}</span>
          ${report
            ? html`<span class="count">
                ${report.summary.places === 1
                  ? t("place_1")
                  : t("places_n", { n: report.summary.places })}
              </span>`
            : nothing}
        </div>
        <div class="row muted">
          ${this._busy === "orphans" || !report
            ? t("searching")
            : report.orphans.length
              ? t("orphans_text")
              : t("orphans_none")}
        </div>
        ${(report?.orphans ?? []).map(
          (orphan) =>
            html`<div class="orphan">
              <div class="top">
                <span class="mono">${orphan.entity_id}</span>
                <button
                  type="button"
                  class="link"
                  ?disabled=${!!this._busy}
                  @click=${() => {
                    this._orphan = orphan.entity_id;
                    this._query = "";
                    void this.updateComplete.then(() =>
                      this.renderRoot.querySelector<HTMLInputElement>("#entity")?.focus(),
                    );
                  }}
                >
                  ${t("orphans_assign")}
                </button>
              </div>
              ${orphan.sources.map(
                (source) =>
                  html`<span class="muted">
                    ${this._sourceTitle(source)}:
                    ${source.findings
                      .slice(0, 3)
                      .map((finding) => this._findingLabel(source, finding))
                      .join(", ")}${source.findings.length > 3
                      ? ` +${source.findings.length - 3}`
                      : ""}
                  </span>`,
              )}
            </div>`,
        )}
        ${report && !report.dashboards_readable
          ? html`<div class="row muted">${t("dashboards_unreadable")}</div>`
          : nothing}
        ${report
          ? html`<div class="row">
              <button
                type="button"
                class="link"
                ?disabled=${!!this._busy}
                @click=${() => void this._loadOrphans()}
              >
                ${t("orphans_again")}
              </button>
            </div>`
          : nothing}
      </section>
    `;
  }

  /** Old IDs that are still in use after a rename made elsewhere in Home Assistant. */
  private _renderPending(): TemplateResult | typeof nothing {
    const t = this._t;
    const pairs = this._pending.flatMap((batch) =>
      Object.entries(batch.renames).map(([oldId, newId]) => ({
        oldId,
        newId,
        places: batch.places[oldId] ?? 0,
      })),
    );
    if (!pairs.length) return nothing;
    const places = pairs.reduce((sum, pair) => sum + pair.places, 0);
    const hidden = pairs.length - VISIBLE_RENAMES;
    return html`
      <div class="note info" role="status">
        <div class="body">
          <strong>
            ${places === 1 ? t("pending_heading_1") : t("pending_heading_n", { n: places })}
          </strong>
          <span>${t("pending_text")}</span>
          <ul class="mono">
            ${pairs
              .slice(0, VISIBLE_RENAMES)
              .map(
                (pair) => html`<li>${pair.oldId} → ${pair.newId} (${pair.places})</li>`,
              )}
            ${hidden > 0 ? html`<li>${t("more_renames", { n: hidden })}</li>` : nothing}
          </ul>
          <div class="actions" style="justify-content:flex-start">
            <button
              type="button"
              class="btn primary"
              ?disabled=${!!this._busy}
              @click=${this._followUp}
            >
              ${this._busy === "follow" ? t("searching") : t("pending_show")}
            </button>
          </div>
        </div>
      </div>
    `;
  }

  private _renderPicker(): TemplateResult {
    const t = this._t;
    const { shown: options, total } = this._open ? this._options() : { shown: [], total: 0 };
    return html`
      <div
        class="field"
        @focusout=${(event: FocusEvent) => {
          if (!(event.currentTarget as HTMLElement).contains(event.relatedTarget as Node)) {
            this._open = false;
          }
        }}
      >
        <label class="name" for="entity">${t("entity")}</label>
        <input
          id="entity"
          type="text"
          autocomplete="off"
          spellcheck="false"
          role="combobox"
          aria-expanded=${this._open ? "true" : "false"}
          aria-controls="entity-options"
          placeholder=${t("entity_placeholder")}
          .value=${this._query}
          @focus=${() => (this._open = true)}
          @input=${(event: InputEvent) => {
            this._query = (event.target as HTMLInputElement).value;
            this._open = true;
            this._active = 0;
          }}
          @keydown=${(event: KeyboardEvent) => this._queryKey(event, options)}
        />
        ${this._open
          ? html`<ul class="options" id="entity-options" role="listbox">
              ${options.length
                ? options.map(
                    (option, index) =>
                      html`<li role="option" aria-selected=${index === this._active ? "true" : "false"}>
                        <button
                          type="button"
                          tabindex="-1"
                          class=${index === this._active ? "active" : ""}
                          @click=${() => this._pick(option)}
                        >
                          <span class="top">
                            <span>${option.name}</span>
                            ${option.area ? html`<span class="muted">${option.area}</span>` : nothing}
                          </span>
                          <span class="mono muted">${option.id}</span>
                        </button>
                      </li>`,
                  )
                : html`<li class="empty">${t("entity_none")}</li>`}
              ${total > options.length
                ? html`<li class="more-options">
                    ${t("entity_more", { shown: options.length, total })}
                  </li>`
                : nothing}
            </ul>`
          : nothing}
      </div>
    `;
  }

  private _renderPicked(): TemplateResult {
    const t = this._t;
    const name = this._name(this._entityId);
    const { area, device } = this._place(this._entityId);
    const check = this._check();
    const suggestions = this._suggestions();
    const untouched = this._newId === this._entityId;
    return html`
      <div class="field">
        <span class="name" style="font-weight:500">${t("entity")}</span>
        <div class="picked">
          <div>
            <span>${name}</span>
            <span class="mono muted">${this._entityId}</span>
            ${area || device
              ? html`<span class="muted">${[area, device].filter(Boolean).join(" · ")}</span>`
              : nothing}
          </div>
          <button type="button" class="link" @click=${this._unpick}>${t("entity_change")}</button>
        </div>
      </div>
      <div class="field">
        <label class="name" for="new-id">${t("new_id")}</label>
        <div class="idbox ${untouched ? "" : check.ok ? "ok" : "bad"}">
          <span class="prefix">${this._domain}.</span>
          <input
            id="new-id"
            type="text"
            autocomplete="off"
            autocapitalize="none"
            spellcheck="false"
            aria-describedby="new-id-hint"
            .value=${this._objectId}
            @input=${(event: InputEvent) => {
              this._objectId = (event.target as HTMLInputElement).value.trim();
            }}
          />
        </div>
        <span id="new-id-hint" class="hint ${untouched ? "muted" : check.ok ? "ok" : "bad"}">
          ${check.ok ? iconCheck : nothing} ${untouched ? t("id_empty") : check.text}
        </span>
      </div>
      ${suggestions.length
        ? html`<div class="field">
            <span class="muted">${t("suggestions")}</span>
            <div class="chips">
              ${suggestions.map(
                (suggestion) =>
                  html`<button
                    type="button"
                    class="chip ${suggestion === this._objectId ? "on" : ""}"
                    @click=${() => (this._objectId = suggestion)}
                  >
                    ${suggestion}
                  </button>`,
              )}
            </div>
          </div>`
        : nothing}
      <p class="muted" style="margin:0">${t("keeps_name", { name })}</p>
      <div class="actions">
        <button type="submit" class="btn primary" ?disabled=${!check.ok || !!this._busy}>
          ${this._busy === "search" ? t("searching") : t("search")}
        </button>
      </div>
    `;
  }

  private _when(job: Job): string {
    if (!job.created) return "";
    const date = new Date(job.created);
    if (Number.isNaN(date.getTime())) return "";
    return new Intl.DateTimeFormat(this._language, {
      dateStyle: "medium",
      timeStyle: "short",
    }).format(date);
  }

  private _renderRecent(): TemplateResult {
    const t = this._t;
    const jobs = this._jobs.slice(0, 6);
    return html`
      <aside class="card side" aria-label=${t("recent")}>
        <div class="card-title"><span>${t("recent")}</span></div>
        ${jobs.length
          ? jobs.map((job) => {
              const targets = Object.values(job.renames);
              const places = job.places === 1 ? t("place_1") : t("places_n", { n: job.places });
              return html`<div class="row" style="display:flex;flex-direction:column;gap:2px">
                <span class="mono">${targets[0] ?? job.job_id}${targets.length > 1 ? ` +${targets.length - 1}` : ""}</span>
                <span class="muted">
                  ${this._when(job)} · ${places} ·
                  ${job.status === "done"
                    ? this._confirmUndo === job.job_id
                      ? html`${t("undo_confirm")}
                          <button type="button" class="link" @click=${() => this._undo(job.job_id)}>
                            ${t("yes")}
                          </button>
                          /
                          <button type="button" class="link" @click=${() => (this._confirmUndo = "")}>
                            ${t("no")}
                          </button>`
                      : html`<button
                          type="button"
                          class="link"
                          ?disabled=${!!this._busy}
                          @click=${() => (this._confirmUndo = job.job_id)}
                        >
                          ${this._busy === "undo" ? t("undoing") : t("undo")}
                        </button>`
                    : t(`status_${job.status}` as "status_undone")}
                </span>
              </div>`;
            })
          : html`<div class="row muted">${t("recent_none")}</div>`}
      </aside>
    `;
  }

  private _sourceTitle(source: Pick<Source, "name" | "kind" | "title">): string {
    if (source.kind === "file") return source.name;
    const t = this._t;
    if (source.kind === "energy") return t("energy_settings");
    if (source.kind === "helper") return `${t("helper")} · ${source.title}`;
    if (source.kind === "person") return `${t("person")} · ${source.title}`;
    const path = source.name.slice("dashboard:".length);
    const title = this.hass.panels[path]?.title;
    return `${t("dashboard")} · ${title || (path === "lovelace" ? t("dashboard_default") : path)}`;
  }

  private _findingLabel(source: Pick<Source, "kind">, finding: Finding): string {
    const t = this._t;
    if (source.kind === "file") {
      const parts = [t("line", { n: finding.line ?? 0 })];
      if (finding.where === "comment") parts.push(t("where_comment"));
      if (finding.where === "key") parts.push(t("where_key"));
      return parts.join(" · ");
    }
    const steps: string[] = [];
    for (const step of finding.path ?? []) {
      if (/^\d+$/.test(step) && steps.length) steps[steps.length - 1] += ` ${Number(step) + 1}`;
      else steps.push(step);
    }
    const shown = (steps.length > 4 ? "… › " : "") + steps.slice(-4).join(" › ");
    return shown + (finding.in_key ? ` · ${t("where_key")}` : "");
  }

  private _snippet(finding: Finding): TemplateResult {
    const text = finding.snippet;
    let at = finding.offset;
    if (text.slice(at, at + finding.old.length) !== finding.old) at = text.indexOf(finding.old);
    if (at < 0) {
      return html`<span class="del">${finding.old}</span><span class="ins">${finding.new}</span>`;
    }
    let before = text.slice(0, at);
    let after = text.slice(at + finding.old.length);
    if (before.length > 70) before = `…${before.slice(-70)}`;
    if (after.length > 70) after = `${after.slice(0, 70)}…`;
    return html`${before}<span class="del">${finding.old}</span><span class="ins">${finding.new}</span>${after}`;
  }

  private _problem(problem: Problem): string {
    const key = `problem_${problem.code}` as "problem_same_id";
    return this._t(key, { id: problem.entity_id, detail: problem.detail });
  }

  private _renderGroup(source: Source): TemplateResult | typeof nothing {
    if (!source.findings.length) return nothing;
    const t = this._t;
    const on = this._checked[source.name] ?? new Set<number>();
    const open = this._expanded.has(source.name);
    const shown = open ? source.findings : source.findings.slice(0, VISIBLE_PER_GROUP);
    const hidden = source.findings.length - VISIBLE_PER_GROUP;
    const title = this._sourceTitle(source);
    return html`
      <section class="card group" aria-label=${title}>
        <div class="card-title">
          <span class=${source.kind === "file" ? "mono" : ""}>${title}</span>
          <span class="count">
            ${on.size} / ${source.findings.length}
          </span>
        </div>
        ${shown.map((finding) => {
          const id = `f-${source.name}-${finding.index}`;
          const checked = on.has(finding.index);
          return html`<label class="finding ${checked ? "" : "off"}" for=${id}>
            <input
              id=${id}
              type="checkbox"
              .checked=${checked}
              @change=${(event: Event) =>
                this._toggle(source, finding, (event.target as HTMLInputElement).checked)}
            />
            <span class="body">
              <span class="muted">${this._findingLabel(source, finding)}</span>
              <span class="mono">${this._snippet(finding)}</span>
            </span>
            <span class="badge ${finding.confidence}">${t(finding.confidence)}</span>
          </label>`;
        })}
        <div class="more">
          ${hidden > 0
            ? html`<button type="button" class="link" @click=${() => this._expand(source)}>
                ${open ? t("show_less") : t("show_more", { n: hidden })}
              </button>`
            : nothing}
          <span class="muted">
            <button type="button" class="link" @click=${() => this._toggleAll(source, true)}>
              ${t("select_all")}
            </button>
            /
            <button type="button" class="link" @click=${() => this._toggleAll(source, false)}>
              ${t("select_none")}
            </button>
          </span>
        </div>
      </section>
    `;
  }

  private _renderPreview(): TemplateResult {
    const t = this._t;
    const preview = this._preview!;
    const pairs = Object.entries(preview.renames);
    const follow = preview.already_renamed;
    const summary = preview.summary;
    const warnings = preview.sources.flatMap((source) =>
      source.warnings.map((warning) => ({ source, warning })),
    );
    const selected = this._selected;
    const label =
      selected === 1
        ? t("apply_1")
        : selected === 0 && !follow
          ? t("apply_0")
          : t("apply_n", { n: selected });
    return html`
      <div class="head">
        <div class="step">${t("step", { n: 2 })} · ${t("step_preview")}</div>
        <h1>
          ${!summary.places
            ? t("preview_nothing")
            : follow
              ? t("preview_heading_follow_up")
              : t("preview_heading")}
        </h1>
        ${pairs.slice(0, VISIBLE_RENAMES).map(
          ([oldId, newId]) =>
            html`<div class="rename">
              <span class="tag old">${oldId}</span>
              <span class="muted" style="display:flex">${iconArrow}</span>
              <span class="tag new">${newId}</span>
            </div>`,
        )}
        ${pairs.length > VISIBLE_RENAMES
          ? html`<span class="muted">
              ${t("more_renames", { n: pairs.length - VISIBLE_RENAMES })}
            </span>`
          : nothing}
      </div>
      ${this._renderMessages()}
      ${preview.problems.length
        ? html`<div class="note error" role="alert">
            ${iconWarn}
            <div class="body">
              <strong>${t("problems_heading")}</strong>
              <ul>
                ${preview.problems.map((problem) => html`<li>${this._problem(problem)}</li>`)}
              </ul>
            </div>
          </div>`
        : nothing}
      ${summary.places
        ? html`<div class="pills">
            <span class="pill"><strong>${summary.places}</strong> ${t("pill_places")}</span>
            <span class="pill"
              ><strong>${preview.sources.filter((s) => s.findings.length).length}</strong>
              ${t("pill_sources")}</span
            >
            ${summary.uncertain
              ? html`<span class="pill"
                  ><strong>${summary.uncertain}</strong> ${t("pill_uncertain")}</span
                >`
              : nothing}
            ${summary.warnings
              ? html`<span class="pill warn"
                  >${summary.warnings === 1
                    ? t("pill_manual_1")
                    : t("pill_manual_n", { n: summary.warnings })}</span
                >`
              : nothing}
          </div>`
        : follow
          ? nothing
          : html`<p class="muted" style="margin:0">${t("nothing_text")}</p>`}
      ${preview.sources.map((source) => this._renderGroup(source))}
      ${summary.action_calls
        ? html`<div class="note info" role="note">
            <div class="body">
              <span
                >${summary.action_calls === 1
                  ? t("kept_1")
                  : t("kept_n", { n: summary.action_calls })}</span
              >
            </div>
          </div>`
        : nothing}
      ${warnings.length
        ? html`<div class="note" role="note">
            ${iconWarn}
            <div class="body">
              <strong>${t("manual_heading")}</strong>
              <span>${t("manual_text")}</span>
              <ul>
                ${warnings.map(
                  ({ source, warning }) =>
                    html`<li>
                      ${this._sourceTitle(source)}, ${t("line", { n: warning.line })}<br />
                      <span class="mono">${warning.snippet}</span>
                    </li>`,
                )}
              </ul>
            </div>
          </div>`
        : nothing}
      ${preview.notices.length
        ? html`<div class="note" role="note">
            ${iconWarn}
            <div class="body">
              <strong>${t("notices_heading")}</strong>
              <span>${t("notices_text")}</span>
              <ul>
                ${preview.notices.map((notice) => this._renderNotice(notice))}
              </ul>
            </div>
          </div>`
        : nothing}
      ${!preview.dashboards_readable
        ? html`<p class="muted" style="margin:0">${t("dashboards_unreadable")}</p>`
        : nothing}
      ${preview.skipped_files.length
        ? html`<p class="muted" style="margin:0">
            ${t("skipped_files", { files: preview.skipped_files.join(", ") })}
          </p>`
        : nothing}
      <div class="footer">
        <span class="muted">${follow ? t("footer_hint_follow_up") : t("footer_hint")}</span>
        <span class="actions">
          <button
            type="button"
            class="btn"
            ?disabled=${!!this._busy}
            @click=${() => {
              this._view = "form";
              this._error = "";
            }}
          >
            ${t("back")}
          </button>
          <button
            type="button"
            class="btn primary"
            ?disabled=${!preview.ok || !!this._busy || (follow && selected === 0)}
            @click=${this._apply}
          >
            ${this._busy === "apply" ? t("applying") : label}
          </button>
        </span>
      </div>
    `;
  }

  private _renderResult(): TemplateResult {
    const t = this._t;
    const result = this._result!;
    const changed = result.places_changed;
    const newIds = Object.values(this._preview?.renames ?? {});
    const left = result.places_left + result.warnings + (result.notices_left?.length ?? 0);
    const lines: { ok: boolean; text: string }[] = [];
    const settings = result.settings_changed.length;
    if (result.files_changed.length || result.dashboards_changed.length || settings) {
      lines.push({ ok: true, text: t("ok_backup") });
      const files = result.files_changed.length;
      const dashboards = result.dashboards_changed.length;
      const parts = [
        files ? (files === 1 ? t("files_1") : t("files_n", { n: files })) : "",
        dashboards
          ? dashboards === 1
            ? t("dashboards_1")
            : t("dashboards_n", { n: dashboards })
          : "",
        settings ? (settings === 1 ? t("settings_1") : t("settings_n", { n: settings })) : "",
      ].filter(Boolean);
      const what =
        parts.length > 2
          ? `${parts.slice(0, -1).join(", ")}${t("and")}${parts[parts.length - 1]}`
          : parts.join(t("and"));
      lines.push({ ok: true, text: t("ok_changed", { what }) });
    }
    if (result.files_changed.length) lines.push({ ok: true, text: t("ok_config") });
    if (result.entities_renamed.length) lines.push({ ok: true, text: t("ok_renamed") });
    if (result.reload === "ok") lines.push({ ok: true, text: t("ok_reload") });
    if (result.reload === "failed") {
      lines.push({ ok: false, text: t("bad_reload", { list: result.reload_failed.join(", ") }) });
    }
    if (result.verified === true) {
      lines.push({
        ok: true,
        text: result.places_left ? t("ok_verified_left") : t("ok_verified_none"),
      });
    } else if (result.verified === false) {
      lines.push({ ok: false, text: t("bad_verified", { n: result.places_left }) });
    }
    return html`
      <div class="head">
        <div class="step">${t("step", { n: 3 })} · ${t("step_done")}</div>
        <h1>
          ${changed === 0 ? t("done_0") : changed === 1 ? t("done_1") : t("done_n", { n: changed })}
        </h1>
        <span class="mono" style="color:var(--re-good-text)">${newIds.join(", ")}</span>
      </div>
      ${this._renderMessages()}
      <div class="columns">
        <ul class="card checks">
          ${lines.map(
            (line) =>
              html`<li style=${line.ok ? "" : "color:var(--re-warn-text)"}>
                ${line.ok ? iconCheck : iconWarn}<span>${line.text}</span>
              </li>`,
          )}
        </ul>
        <div class="stack">
          ${left
            ? html`<div class="note" role="note">
                <div class="body">
                  <strong
                    >${left === 1 ? t("left_heading_1") : t("left_heading_n", { n: left })}</strong
                  >
                  <span>${t("left_text")}</span>
                  ${this._renderLeft()}
                </div>
              </div>`
            : nothing}
          <div class="card panel-body">
            <span>${result.already_renamed ? t("undo_text_follow_up") : t("undo_text")}</span>
            <div class="actions">
              <button
                type="button"
                class="btn"
                ?disabled=${!!this._busy}
                @click=${() => this._undo(result.job_id)}
              >
                ${this._busy === "undo" ? t("undoing") : t("undo")}
              </button>
              <button type="button" class="btn primary" @click=${this._another}>
                ${t("another")}
              </button>
            </div>
          </div>
          <span class="muted">
            ${t("coffee_text")}
            <a href=${COFFEE_URL} target="_blank" rel="noopener noreferrer">${t("coffee_link")}</a>
          </span>
        </div>
      </div>
    `;
  }

  /** The places that still need a look: unticked findings and run-time warnings. */
  private _renderLeft(): TemplateResult | typeof nothing {
    const preview = this._preview;
    if (!preview) return nothing;
    const t = this._t;
    const items: TemplateResult[] = [];
    for (const source of preview.sources) {
      const on = this._checked[source.name] ?? new Set<number>();
      for (const finding of source.findings) {
        if (!on.has(finding.index)) {
          items.push(
            html`<li>
              ${this._sourceTitle(source)}, ${this._findingLabel(source, finding)}
            </li>`,
          );
        }
      }
      for (const warning of source.warnings) {
        items.push(
          html`<li>
            ${this._sourceTitle(source)}, ${t("line", { n: warning.line })}<br />
            <span class="mono">${warning.snippet}</span>
          </li>`,
        );
      }
    }
    for (const notice of this._result?.notices_left ?? []) items.push(this._renderNotice(notice));
    return items.length ? html`<ul>${items.slice(0, 12)}</ul>` : nothing;
  }

  private _renderNotice(notice: Notice): TemplateResult {
    const t = this._t;
    const owner =
      notice.kind === "area"
        ? t("area")
        : notice.kind === "assistant"
          ? t("assistant")
          : notice.integration;
    return html`<li>
      ${owner} · ${notice.title}<br />
      <span class="mono">${notice.entity_ids.join(", ")}</span>
    </li>`;
  }
}

declare global {
  interface HTMLElementTagNameMap {
    "rename-everywhere-panel": RenameEverywherePanel;
  }
}
