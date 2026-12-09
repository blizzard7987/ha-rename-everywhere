// Texts of the page. English is the fallback for every other language.

const en = {
  title: "Rename Everywhere",
  step: "Step {n} of 3",
  step_rename: "Rename",
  step_preview: "Preview",
  step_done: "Done",

  form_heading: "Which entity should get a new ID?",
  entity: "Entity",
  entity_placeholder: "Search by name or ID",
  entity_more: "Showing {shown} of {total}. Keep typing to narrow it down.",
  entity_none: "No entity matches.",
  entity_change: "Choose another",
  new_id: "New ID",
  suggestions: "Suggestions from area and name",
  keeps_name: "The display name “{name}” stays as it is. History and statistics move along.",
  search: "Find every place",
  searching: "Searching…",
  id_ok: "Valid and not taken yet",
  id_empty: "Enter the new ID.",
  id_invalid: "Only lower-case letters, digits and underscores, not at the start or end.",
  id_same: "This is the current ID.",
  id_taken: "Another entity already has this ID.",

  recent: "Recently renamed",
  recent_none: "Nothing renamed yet.",
  places_n: "{n} places",
  place_1: "1 place",
  undo: "Undo",
  undo_confirm: "Put everything back?",
  yes: "Yes",
  no: "No",
  undoing: "Putting back…",
  status_undone: "undone",
  status_rolled_back: "not carried out",
  status_in_progress: "interrupted",
  undo_done: "Everything is back as it was.",
  undo_force: "Restore the backup anyway",
  undo_force_hint: "Edits made after the rename will be lost.",

  preview_heading: "This will change",
  preview_nothing: "Nothing uses this ID",
  nothing_text:
    "No file, no dashboard and no helper refers to this entity. You can still rename it: history and statistics move along.",
  pill_places: "places",
  pill_sources: "locations",
  pill_manual_1: "1 place to check by hand",
  pill_manual_n: "{n} places to check by hand",
  pill_uncertain: "uncertain, not ticked",
  dashboard: "Dashboard",
  dashboard_default: "Overview",
  helper: "Helper",
  person: "Person",
  energy_settings: "Energy settings",
  settings_1: "1 setting",
  settings_n: "{n} settings",
  notices_heading: "Settings of other integrations",
  notices_text:
    "These integrations keep the ID in their own settings. Rename Everywhere never changes those. Some follow a rename by themselves; the result says which still use the old ID.",
  line: "Line {n}",
  where_comment: "comment",
  where_key: "key",
  certain: "certain",
  likely: "likely",
  uncertain: "uncertain",
  show_more: "Show {n} more",
  show_less: "Show fewer",
  select_all: "All",
  select_none: "None",
  manual_heading: "Please check by hand",
  manual_text:
    "These places put an ID together while they run. They may mean this entity and cannot be changed automatically.",
  kept_1:
    "1 action call stays as it is. Home Assistant names a script\u2019s action after its key in the file, not after its entity ID, so the call keeps working.",
  kept_n:
    "{n} action calls stay as they are. Home Assistant names a script\u2019s action after its key in the file, not after its entity ID, so the calls keep working.",
  problems_heading: "This rename is not possible",
  problem_invalid_old_id: "{id} is not a valid entity ID.",
  problem_invalid_new_id: "{detail} is not a valid entity ID.",
  problem_same_id: "The new ID is the current one.",
  problem_domain_changed: "The part before the dot cannot change ({id} → {detail}).",
  problem_duplicate_target: "{detail} is used as a new ID twice.",
  problem_unknown_entity: "{id} does not exist.",
  problem_target_exists: "{detail} is already taken.",
  problem_not_in_registry:
    "{id} has no unique ID, so Home Assistant cannot rename it. Change it where it is defined.",
  skipped_files: "Not searched (too large or unreadable): {files}",
  dashboards_unreadable: "Dashboards could not be read and are not part of this preview.",
  footer_hint: "Everything is backed up first. Then Home Assistant checks the configuration.",
  back: "Back",
  apply_n: "Change {n} places",
  apply_1: "Change 1 place",
  apply_0: "Rename the entity",
  applying: "Changing…",

  done_n: "{n} places changed",
  done_1: "1 place changed",
  done_0: "Entity renamed",
  ok_backup: "Backup created",
  ok_changed: "{what} changed",
  files_1: "1 file",
  files_n: "{n} files",
  dashboards_1: "1 dashboard",
  dashboards_n: "{n} dashboards",
  and: " and ",
  ok_config: "Configuration checked, no new errors",
  ok_renamed: "Entity renamed, history moved along",
  ok_reload: "Reloaded, no restart needed",
  bad_reload: "Reloading failed for {list}. Restart Home Assistant to be sure.",
  ok_verified_none: "Checked again: the old ID is gone",
  ok_verified_left: "Checked again: the old ID only remains where you left it",
  bad_verified: "Checked again: {n} places still use the old ID",
  left_heading_1: "1 place left for you",
  left_heading_n: "{n} places left for you",
  left_text:
    "Places you unticked, places that build the ID while they run, and settings of other integrations that still hold it.",
  undo_text: "Not right after all? Undo puts every place and the old ID back.",
  another: "Rename another",
  coffee_text: "Did it save you an evening?",
  coffee_link: "Buy me a coffee",
  error_heading: "That did not work",

  pending_heading_1: "1 place still uses an old ID",
  pending_heading_n: "{n} places still use an old ID",
  pending_text:
    "Renamed in Home Assistant itself. Files, dashboards or helpers still name the old ID.",
  pending_show: "Show the places",
  more_renames: "and {n} more",
  preview_heading_follow_up: "These places still use the old ID",
  footer_hint_follow_up:
    "The new ID is in place already. Everything is backed up first, then Home Assistant checks the configuration.",
  undo_text_follow_up:
    "Not right after all? Undo puts every place back. The new ID stays.",
  problem_old_id_in_use:
    "{id} is in use again. Places that name it point at an entity and are left alone.",
  problem_target_missing: "{detail} no longer exists.",
};

type Texts = typeof en;

const de: Texts = {
  title: "Rename Everywhere",
  step: "Schritt {n} von 3",
  step_rename: "Umbenennen",
  step_preview: "Vorschau",
  step_done: "Fertig",

  form_heading: "Welche Entität soll eine neue ID bekommen?",
  entity: "Entität",
  entity_placeholder: "Nach Name oder ID suchen",
  entity_more: "{shown} von {total} angezeigt. Weitertippen grenzt die Auswahl ein.",
  entity_none: "Keine passende Entität.",
  entity_change: "Andere wählen",
  new_id: "Neue ID",
  suggestions: "Vorschläge aus Bereich und Name",
  keeps_name: "Der Anzeigename „{name}“ bleibt, wie er ist. Verlauf und Statistik wandern mit.",
  search: "Fundstellen suchen",
  searching: "Suche läuft…",
  id_ok: "Gültig und noch nicht vergeben",
  id_empty: "Bitte die neue ID eingeben.",
  id_invalid: "Nur Kleinbuchstaben, Ziffern und Unterstriche, nicht am Anfang oder Ende.",
  id_same: "Das ist die bisherige ID.",
  id_taken: "Diese ID hat schon eine andere Entität.",

  recent: "Zuletzt umbenannt",
  recent_none: "Noch nichts umbenannt.",
  places_n: "{n} Stellen",
  place_1: "1 Stelle",
  undo: "Rückgängig",
  undo_confirm: "Alles zurückstellen?",
  yes: "Ja",
  no: "Nein",
  undoing: "Wird zurückgestellt…",
  status_undone: "zurückgestellt",
  status_rolled_back: "nicht ausgeführt",
  status_in_progress: "abgebrochen",
  undo_done: "Alles ist wieder wie vorher.",
  undo_force: "Sicherung trotzdem zurückspielen",
  undo_force_hint: "Änderungen nach der Umbenennung gehen dabei verloren.",

  preview_heading: "Das wird geändert",
  preview_nothing: "Nichts verwendet diese ID",
  nothing_text:
    "Keine Datei und kein Dashboard verweist auf diese Entität. Umbenennen geht trotzdem: Verlauf und Statistik wandern mit.",
  pill_places: "Fundstellen",
  pill_sources: "Orte",
  pill_manual_1: "1 Stelle von Hand prüfen",
  pill_manual_n: "{n} Stellen von Hand prüfen",
  pill_uncertain: "unsicher, nicht angehakt",
  dashboard: "Dashboard",
  dashboard_default: "Übersicht",
  helper: "Helfer",
  person: "Person",
  energy_settings: "Energie-Einstellungen",
  settings_1: "1 Einstellung",
  settings_n: "{n} Einstellungen",
  notices_heading: "Einstellungen anderer Integrationen",
  notices_text:
    "Diese Integrationen führen die ID in ihren eigenen Einstellungen. Rename Everywhere ändert sie nie. Manche ziehen selbst nach; das Ergebnis zeigt, welche die alte ID noch verwenden.",
  line: "Zeile {n}",
  where_comment: "Kommentar",
  where_key: "Schlüssel",
  certain: "sicher",
  likely: "wahrscheinlich",
  uncertain: "unsicher",
  show_more: "{n} weitere zeigen",
  show_less: "Weniger zeigen",
  select_all: "Alle",
  select_none: "Keine",
  manual_heading: "Bitte von Hand prüfen",
  manual_text:
    "Diese Stellen setzen eine ID erst beim Ausführen zusammen. Sie können diese Entität meinen und lassen sich nicht automatisch ändern.",
  kept_1:
    "1 Aktionsaufruf bleibt, wie er ist. Home Assistant benennt die Aktion eines Skripts nach seinem Schl\u00fcssel in der Datei, nicht nach der Entit\u00e4ts-ID. Der Aufruf funktioniert deshalb weiter.",
  kept_n:
    "{n} Aktionsaufrufe bleiben, wie sie sind. Home Assistant benennt die Aktion eines Skripts nach seinem Schl\u00fcssel in der Datei, nicht nach der Entit\u00e4ts-ID. Die Aufrufe funktionieren deshalb weiter.",
  problems_heading: "Diese Umbenennung ist nicht möglich",
  problem_invalid_old_id: "{id} ist keine gültige Entitäts-ID.",
  problem_invalid_new_id: "{detail} ist keine gültige Entitäts-ID.",
  problem_same_id: "Die neue ID ist die bisherige.",
  problem_domain_changed: "Der Teil vor dem Punkt kann sich nicht ändern ({id} → {detail}).",
  problem_duplicate_target: "{detail} wird zweimal als neue ID verwendet.",
  problem_unknown_entity: "{id} gibt es nicht.",
  problem_target_exists: "{detail} ist schon vergeben.",
  problem_not_in_registry:
    "{id} hat keine eindeutige ID, deshalb kann Home Assistant sie nicht umbenennen. Bitte dort ändern, wo sie definiert ist.",
  skipped_files: "Nicht durchsucht (zu groß oder nicht lesbar): {files}",
  dashboards_unreadable:
    "Die Dashboards ließen sich nicht lesen und sind nicht Teil dieser Vorschau.",
  footer_hint: "Vor dem Ändern wird alles gesichert. Danach prüft Home Assistant die Konfiguration.",
  back: "Zurück",
  apply_n: "{n} Stellen ändern",
  apply_1: "1 Stelle ändern",
  apply_0: "Entität umbenennen",
  applying: "Wird geändert…",

  done_n: "{n} Stellen geändert",
  done_1: "1 Stelle geändert",
  done_0: "Entität umbenannt",
  ok_backup: "Sicherung angelegt",
  ok_changed: "{what} geändert",
  files_1: "1 Datei",
  files_n: "{n} Dateien",
  dashboards_1: "1 Dashboard",
  dashboards_n: "{n} Dashboards",
  and: " und ",
  ok_config: "Konfiguration geprüft, keine neuen Fehler",
  ok_renamed: "Entität umbenannt, Verlauf übernommen",
  ok_reload: "Neu geladen, kein Neustart nötig",
  bad_reload:
    "Neu laden ist für {list} gescheitert. Bitte Home Assistant neu starten, um sicherzugehen.",
  ok_verified_none: "Nachgeprüft: die alte ID kommt nicht mehr vor",
  ok_verified_left: "Nachgeprüft: die alte ID steht nur noch dort, wo du sie gelassen hast",
  bad_verified: "Nachgeprüft: {n} Stellen verwenden noch die alte ID",
  left_heading_1: "Noch 1 Stelle von Hand",
  left_heading_n: "Noch {n} Stellen von Hand",
  left_text:
    "Stellen, die du abgewählt hast, Stellen, die die ID erst beim Ausführen bilden, und Einstellungen anderer Integrationen, die sie noch führen.",
  undo_text: "Doch nicht richtig? Rückgängig stellt jede Stelle und die alte ID wieder her.",
  another: "Weitere umbenennen",
  coffee_text: "Hat es dir einen Abend erspart?",
  coffee_link: "Einen Kaffee spendieren",
  error_heading: "Das hat nicht geklappt",

  pending_heading_1: "1 Stelle verwendet noch eine alte ID",
  pending_heading_n: "{n} Stellen verwenden noch eine alte ID",
  pending_text:
    "In Home Assistant selbst umbenannt. Dateien, Dashboards oder Helfer nennen noch die alte ID.",
  pending_show: "Stellen ansehen",
  more_renames: "und {n} weitere",
  preview_heading_follow_up: "Diese Stellen verwenden noch die alte ID",
  footer_hint_follow_up:
    "Die neue ID gilt bereits. Vor dem Ändern wird alles gesichert, danach prüft Home Assistant die Konfiguration.",
  undo_text_follow_up:
    "Doch nicht richtig? Rückgängig stellt jede Stelle wieder her. Die neue ID bleibt.",
  problem_old_id_in_use:
    "{id} ist wieder vergeben. Stellen, die sie nennen, zeigen auf eine Entität und bleiben, wie sie sind.",
  problem_target_missing: "{detail} gibt es nicht mehr.",
};

export type TextKey = keyof Texts;

const languages: Record<string, Texts> = { en, de };

/** The language code Home Assistant is set to, or English if it is unusable. */
export function languageCode(language: unknown): string {
  return typeof language === "string" && language ? language : "en";
}

export function translator(language: unknown) {
  const texts = languages[languageCode(language).split("-")[0]] ?? en;
  return (key: TextKey, values: Record<string, string | number> = {}): string =>
    (texts[key] ?? en[key]).replace(/\{(\w+)\}/g, (_, name: string) => String(values[name] ?? ""));
}

export type Translate = ReturnType<typeof translator>;
