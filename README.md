<div align="center">
  <picture>
    <img src="Source/.private-identity/Powehi.png" width="66" height="66" alt="Pōwehi spiral">
  </picture>
  <h1>Pōwehi</h1>
  <p><img src="Source/.private-identity/CloudzSoftworksIcon.png" width="20" height="20" alt=""> <strong>Modified by Cloudz Softworks</strong></p>
  <p>Private desktop Settings source · Based on Sunbird 0.9.0</p>
</div>

Pōwehi gives the desktop Settings page its own visual identity. The header displays the duotone spiral, publisher credit, current version and live plugin count. It also supports an empty first launch and a text fallback. The General page groups Appearance, Chat, Startup and updates, Developer tools and About.

## Source map

| Area | Files |
| --- | --- |
| Header and About | [Native card](Source/crates/runtime-desktop/src/gpui/cloudz.rs) · [Icon rendering](Source/crates/runtime-desktop/src/gpui/cloudz_ink.rs) |
| Settings | [Shared page](Source/crates/runtime-desktop/src/gpui/page.rs) · [General](Source/crates/runtime-desktop/src/gpui/general.rs) |
| Personalization | [App icon](Source/crates/runtime-desktop/src/app_icon.rs) · [First launch](Source/crates/runtime-desktop/src/onboarding.rs) |
| Lists | [Plugin controls](Source/crates/runtime-desktop/src/gpui/plugins.rs) · [Theme controls](Source/crates/runtime-desktop/src/gpui/themes.rs) |
| Identity | [Product and publisher](Identity.json) · [Original artwork](Source/.private-identity) · [Presentation rules](Studio/identity.py) |
| Revision record | [Source change index](Changes/index.json) · [12 file diffs](Changes) · [Notices](Source/PRIVATE-CHANGES.md) |

## Scope and verification

This private archive preserves all 45 local presentation edits to the 12 original files, both newly authored Rust modules, six complete desktop view files, both PNGs and the authoring tools. The index identifies the upstream revision and both file hashes for each edit. In files that also implement host internals, the diff preserves just the UI edits.

The archive excludes the host runtime, injection and packaging tools, executables, automatic release workflows, local backups and personal data. It cannot install a client or produce a release. There are no installed plugins or themes here. No update channel is configured by this repository. The upstream updater has not been changed.

Run `python -I -B Studio/check_archive.py` from a clean checkout to audit the saved changes without fetching anything. The [isolated Rust checks](Studio/header_contract.rs) use a recording layout adapter and sample both images. They do not launch Phoenix. The [name editor](Rename%20project.pyw) and full-tree identity tests are retained as source for the original local workspace, which has the original inventory and complete desktop files. They require that workspace.

Live Pōwehi rendering and installation remain unverified. The first in-client review must open an empty Settings page before any plugin or theme is added.

## Credits and licence

Cloudz Softworks made the desktop identity and Settings changes on 1 January 2027. Sunbird contributors retain their original credit. The [EUPL 1.2](LICENSE) and [dated change notice](Source/PRIVATE-CHANGES.md) accompany the code. The product and publisher marks are separate assets. Check the rights to those assets before redistributing them.
