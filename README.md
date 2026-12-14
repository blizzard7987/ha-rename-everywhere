<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/blizzard7987/ha-rename-everywhere/main/custom_components/rename_everywhere/brand/dark_icon.png">
    <img src="https://raw.githubusercontent.com/blizzard7987/ha-rename-everywhere/main/custom_components/rename_everywhere/brand/icon.png" width="128" height="128" alt="Rename Everywhere">
  </picture>
</p>

# Rename Everywhere

**Rename an entity. Everything that uses it follows.**

A Home Assistant integration that renames entity IDs and updates every place that
uses them: automations, scripts, your own YAML files and packages, Jinja macro files,
dashboards, helpers, the energy settings and persons. With preview, backup and undo.

> **Status: beta.** It passes its tests against real Home Assistant instances, but
> few people have used it yet. Make a backup of Home Assistant before the first rename.

## What it does

- **Preview first.** Pick an entity, type the new ID, and see every place that would
  change, with the line before and after. Untick what you want to keep.
- **One run, everything in step.** Files, dashboards, helpers and the entity itself
  change together. History and statistics move along with the entity.
- **A safety net.** Every run backs up what it touches. If Home Assistant's
  configuration check finds a new error, everything is put back by itself. A finished
  run can be undone with one click.
- **Renamed it the usual way?** After a rename in Home Assistant's own dialog, a repair
  tells you how many places still use the old ID and updates them for you.
- **Many at once.** Rename a whole device's worth of entities with one
  search-and-replace rule.
- **Find what points nowhere.** List references to entities that no longer exist and
  give them to the entity that is meant.

## What it leaves alone

- `secrets.yaml`, the `.storage` folder and other integrations' code are never read
  or written.
- Settings of other integrations, areas and voice assistants that hold the ID are
  listed, not changed.
- Places that build an ID while they run, such as `'sensor.' ~ room ~ '_temperature'`,
  cannot be rewritten safely. They are shown so you can check them.
- Calls of a script as an action keep working after a rename and stay as they are.

## Installation

Rename Everywhere needs Home Assistant 2026.10 or newer.

1. In Home Assistant, go to **Settings** > **Marketplace** (HACS on older versions).
2. Select **Add from link** and enter `blizzard7987/ha-rename-everywhere`.
3. Open the repository in the list and install it.
4. Restart Home Assistant.
5. Go to **Settings** > **Devices & services** > **Add integration** and choose
   **Rename Everywhere**.

The page then appears in the sidebar. It is for administrators only.

## Support

Found a bug or a place it missed? Please open an
[issue](https://github.com/blizzard7987/ha-rename-everywhere/issues).

Rename Everywhere is free and stays free. If it saved you an evening,
you can [buy me a coffee](https://buymeacoffee.com/blizzard7987).

## Licence

MIT
