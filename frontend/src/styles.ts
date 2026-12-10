import { css } from "lit";

// Every colour comes from the active Home Assistant theme, so the page follows
// light, dark and custom themes. The tints are mixed from the theme's own colours.
export const styles = css`
  :host {
    --re-bg: var(--primary-background-color, #f3f5f8);
    --re-card: var(--card-background-color, #ffffff);
    --re-line: var(--divider-color, #dce1e7);
    --re-text: var(--primary-text-color, #1b1f24);
    --re-muted: var(--secondary-text-color, #4a5560);
    --re-accent: var(--primary-color, #0b5cad);
    --re-on-accent: var(--text-primary-color, #ffffff);
    --re-good: var(--success-color, #1e7a46);
    --re-bad: var(--error-color, #b3261e);
    --re-warn: var(--warning-color, #b7791f);
    --re-good-bg: color-mix(in srgb, var(--re-good) 15%, var(--re-card));
    --re-good-text: color-mix(in srgb, var(--re-good) 62%, var(--re-text));
    --re-bad-bg: color-mix(in srgb, var(--re-bad) 13%, var(--re-card));
    --re-bad-text: color-mix(in srgb, var(--re-bad) 68%, var(--re-text));
    --re-warn-bg: color-mix(in srgb, var(--re-warn) 18%, var(--re-card));
    --re-warn-line: color-mix(in srgb, var(--re-warn) 55%, var(--re-card));
    --re-warn-text: color-mix(in srgb, var(--re-warn) 45%, var(--re-text));
    --re-accent-bg: color-mix(in srgb, var(--re-accent) 13%, var(--re-card));
    --re-accent-text: color-mix(in srgb, var(--re-accent) 70%, var(--re-text));
    --re-mono: var(--ha-font-family-code, "Roboto Mono", ui-monospace, "SFMono-Regular", Menlo, monospace);

    display: flex;
    flex-direction: column;
    min-height: 100vh;
    background: var(--re-bg);
    color: var(--re-text);
    font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif);
    font-size: 15px;
    line-height: 1.45;
    -webkit-font-smoothing: antialiased;
  }
  * {
    box-sizing: border-box;
  }

  .bar {
    position: sticky;
    top: 0;
    z-index: 3;
    display: flex;
    align-items: center;
    gap: 4px;
    height: var(--header-height, 56px);
    padding: 0 12px;
    background: var(--app-header-background-color, var(--re-accent));
    color: var(--app-header-text-color, var(--re-on-accent));
    border-bottom: 1px solid var(--app-header-border-bottom, transparent);
  }
  .bar .mark {
    flex: 0 0 auto;
    margin-left: 6px;
  }
  .bar .name {
    font-size: 20px;
    padding-left: 8px;
  }

  main {
    flex: 1;
    width: 100%;
    max-width: 1080px;
    margin: 0 auto;
    padding: 28px 24px 0;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }
  main.padded {
    padding-bottom: 40px;
  }
  /* Announced regions must exist while empty; they take no room of their own. */
  .live {
    display: contents;
  }
  .head {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .step {
    color: var(--re-muted);
    font-size: 13px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }
  h1 {
    margin: 0;
    font-size: 26px;
    font-weight: 700;
    line-height: 1.2;
    text-wrap: balance;
  }
  .mono {
    font-family: var(--re-mono);
    font-size: 13.5px;
    overflow-wrap: anywhere;
  }
  .muted {
    color: var(--re-muted);
  }
  .columns {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    align-items: flex-start;
  }
  .card {
    background: var(--re-card);
    border: 1px solid var(--re-line);
    border-radius: 12px;
    min-width: 0;
  }
  .card.form {
    flex: 2 1 420px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .card.side {
    flex: 1 1 260px;
    overflow: hidden;
  }
  .card-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    font-weight: 500;
  }
  .card-title .count {
    color: var(--re-muted);
    font-weight: 400;
    white-space: nowrap;
  }
  .row {
    padding: 12px 16px;
    border-top: 1px solid var(--re-line);
  }

  /* Form */
  .field {
    display: flex;
    flex-direction: column;
    gap: 6px;
    position: relative;
  }
  label.name {
    font-weight: 500;
  }
  input[type="text"] {
    min-height: 44px;
    width: 100%;
    padding: 0 12px;
    border-radius: 8px;
    border: 1px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    background: var(--re-card);
    color: var(--re-text);
    font: inherit;
  }
  input[type="text"]:focus-visible,
  button:focus-visible,
  a:focus-visible {
    outline: 2px solid var(--re-accent);
    outline-offset: 2px;
  }
  .options {
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    z-index: 2;
    margin: 4px 0 0;
    padding: 4px;
    list-style: none;
    background: var(--re-card);
    border: 1px solid var(--re-line);
    border-radius: 10px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
    max-height: min(420px, 55vh);
    overflow: auto;
  }
  .options button {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 2px;
    width: 100%;
    min-height: 44px;
    padding: 8px 10px;
    border: 0;
    border-radius: 6px;
    background: none;
    color: inherit;
    font: inherit;
    text-align: left;
    cursor: pointer;
  }
  .options button:hover {
    background: color-mix(in srgb, var(--re-accent) 6%, var(--re-card));
  }
  /* The entry Enter would pick. Stronger than a hover, so the two are not confused. */
  .options button.active {
    background: var(--re-accent-bg);
    box-shadow: inset 3px 0 0 var(--re-accent);
  }
  .options .top {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
    width: 100%;
  }
  .options .top .muted {
    flex: 0 0 auto;
    font-size: 13px;
  }
  .options .more-options {
    position: sticky;
    bottom: -4px;
    margin: 4px -4px -4px;
    padding: 10px 14px;
    background: var(--re-card);
    border-top: 1px solid var(--re-line);
    color: var(--re-muted);
    font-size: 13px;
  }
  .options .empty {
    padding: 12px 10px;
    color: var(--re-muted);
  }
  .picked {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 16px;
    align-items: center;
    justify-content: space-between;
    padding: 10px 12px;
    border-radius: 8px;
    background: var(--re-bg);
    border: 1px solid var(--re-line);
  }
  .picked > div {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }
  .idbox {
    display: flex;
    align-items: stretch;
    border: 2px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    border-radius: 8px;
    overflow: hidden;
    font-family: var(--re-mono);
  }
  .idbox.ok {
    border-color: var(--re-good);
  }
  .idbox.bad {
    border-color: var(--re-bad);
  }
  .idbox .prefix {
    display: flex;
    align-items: center;
    padding: 0 12px;
    background: var(--re-bg);
    color: var(--re-muted);
    white-space: nowrap;
  }
  .idbox input {
    flex: 1;
    min-width: 0;
    border: 0;
    border-radius: 0;
    font-family: inherit;
  }
  .idbox input:focus-visible {
    outline: none;
  }
  .idbox:focus-within {
    box-shadow: 0 0 0 2px color-mix(in srgb, var(--re-accent) 35%, transparent);
  }
  .hint {
    display: flex;
    align-items: center;
    gap: 6px;
    min-height: 22px;
  }
  .hint.ok {
    color: var(--re-good-text);
  }
  .hint.bad {
    color: var(--re-bad-text);
  }
  .chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .chip {
    min-height: 44px;
    padding: 0 14px;
    border-radius: 999px;
    border: 1px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    background: var(--re-card);
    color: var(--re-text);
    font-family: var(--re-mono);
    font-size: 14px;
    cursor: pointer;
  }
  .chip.on {
    border-color: var(--re-accent);
    background: var(--re-accent-bg);
    color: var(--re-accent-text);
  }
  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    justify-content: flex-end;
  }

  /* Buttons */
  .btn {
    min-height: 44px;
    padding: 0 18px;
    border-radius: 8px;
    border: 1px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    background: var(--re-card);
    color: var(--re-text);
    font: inherit;
    cursor: pointer;
  }
  .btn.primary {
    padding: 0 20px;
    border-color: transparent;
    background: var(--re-accent);
    color: var(--re-on-accent);
    font-weight: 500;
  }
  .btn:disabled {
    opacity: 0.5;
    cursor: default;
  }
  .link {
    padding: 0;
    border: 0;
    background: none;
    color: var(--re-accent);
    font: inherit;
    text-decoration: underline;
    cursor: pointer;
  }
  a {
    color: var(--re-accent);
  }

  /* Preview */
  .rename {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    font-family: var(--re-mono);
    font-size: 14px;
  }
  .tag {
    padding: 4px 10px;
    border-radius: 6px;
    overflow-wrap: anywhere;
  }
  .tag.old,
  .del {
    background: var(--re-bad-bg);
    color: var(--re-bad-text);
  }
  .tag.new,
  .ins {
    background: var(--re-good-bg);
    color: var(--re-good-text);
  }
  .del {
    text-decoration: line-through;
    border-radius: 3px;
    padding: 0 2px;
  }
  .ins {
    border-radius: 3px;
    padding: 0 2px;
    margin-left: 2px;
  }
  .off .del {
    text-decoration: none;
    background: none;
    color: inherit;
    padding: 0;
  }
  .off .ins {
    display: none;
  }
  .pills {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }
  .pill {
    padding: 6px 12px;
    border-radius: 999px;
    background: var(--re-card);
    border: 1px solid var(--re-line);
  }
  .pill.warn {
    background: var(--re-warn-bg);
    border-color: var(--re-warn-line);
    color: var(--re-warn-text);
  }
  .group {
    overflow: hidden;
  }
  .finding {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    padding: 12px 16px;
    border-top: 1px solid var(--re-line);
    cursor: pointer;
  }
  .finding input {
    flex: 0 0 auto;
    width: 20px;
    height: 20px;
    margin: 2px 0 0;
    accent-color: var(--re-accent);
  }
  .finding .body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .badge {
    flex: 0 0 auto;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 13px;
    white-space: nowrap;
  }
  .badge.certain {
    background: var(--re-good-bg);
    color: var(--re-good-text);
  }
  .badge.likely {
    background: var(--re-accent-bg);
    color: var(--re-accent-text);
  }
  .badge.uncertain {
    background: var(--re-warn-bg);
    color: var(--re-warn-text);
  }
  .more {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 20px;
    padding: 10px 16px;
    border-top: 1px solid var(--re-line);
  }
  .note {
    display: flex;
    gap: 12px;
    padding: 14px 16px;
    border-radius: 12px;
    background: var(--re-warn-bg);
    border: 1px solid var(--re-warn-line);
    color: var(--re-warn-text);
  }
  .note.error {
    background: var(--re-bad-bg);
    border-color: color-mix(in srgb, var(--re-bad) 50%, var(--re-card));
    color: var(--re-bad-text);
  }
  .note.info {
    background: var(--re-accent-bg);
    border-color: color-mix(in srgb, var(--re-accent) 40%, var(--re-card));
    color: var(--re-accent-text);
  }
  .note.good {
    background: var(--re-good-bg);
    border-color: color-mix(in srgb, var(--re-good) 45%, var(--re-card));
    color: var(--re-good-text);
  }
  .note svg {
    flex: 0 0 auto;
  }
  .note .body {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .note ul {
    margin: 0;
    padding-left: 18px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .footer {
    position: sticky;
    bottom: 0;
    margin: auto -24px 0;
    padding: 14px 24px;
    background: var(--re-card);
    border-top: 1px solid var(--re-line);
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    align-items: center;
    justify-content: space-between;
  }
  .footer .actions {
    flex: 1 0 auto;
  }

  /* Result */
  .checks {
    flex: 1 1 320px;
    margin: 0;
    padding: 8px 0;
    list-style: none;
  }
  .checks li {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 10px 16px;
  }
  .checks svg {
    flex: 0 0 auto;
    margin-top: 2px;
  }
  .main-column {
    flex: 2 1 420px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .main-column > .card.form {
    flex: 0 0 auto;
  }
  .tools {
    display: flex;
    flex-wrap: wrap;
    gap: 6px 20px;
    padding: 0 4px;
  }
  .check {
    display: flex;
    align-items: center;
    gap: 8px;
    min-height: 44px;
    cursor: pointer;
  }
  .check input {
    width: 18px;
    height: 18px;
    accent-color: var(--re-accent);
  }
  .pairs {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
    max-height: 264px;
    overflow-y: auto;
  }
  .pairs li {
    overflow-wrap: anywhere;
  }
  .orphan {
    padding: 12px 16px;
    border-top: 1px solid var(--re-line);
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .orphan .top {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: baseline;
    gap: 4px 12px;
  }
  .orphan .mono {
    overflow-wrap: anywhere;
  }
  .stack {
    flex: 1 1 320px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .panel-body {
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .panel-body .actions {
    justify-content: flex-start;
  }

  @media (max-width: 600px) {
    main {
      padding: 20px 16px 0;
    }
    .footer {
      margin: auto -16px 0;
      padding: 10px 16px;
    }
    /* The screen is short: the buttons matter more than the reassurance. */
    .footer > .muted {
      display: none;
    }
    .footer .btn {
      flex: 1 1 auto;
    }
    h1 {
      font-size: 22px;
    }
    .finding {
      flex-wrap: wrap;
    }
    .finding .badge {
      margin-left: 32px;
    }
  }
`;
