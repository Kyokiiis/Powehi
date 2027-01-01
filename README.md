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

## Source archive

[Open the complete source listing](Source) · [Desktop code](Source/crates/runtime-desktop/src) · [All crates](Source/crates) · [Documentation](Source/docs)

The Source directory preserves the local Pōwehi source tree with all 751 Rust files and all desktop UI edits. The separate Changes directory records the 45 presentation edits against 12 original files. This is a private, source-only backup. The local signing key and two precompiled Android libraries are excluded. Upstream workflow files are archived under Source and do not run as repository workflows. No update mechanism was changed.

## Verification

Run `python -I -B Studio/check_archive.py` to verify this snapshot and the desktop changes. The [isolated Rust checks](Studio/header_contract.rs) use a recording layout adapter and reference alpha data for both icons. They do not launch Phoenix. The full-tree identity audit requires the separate original local inventory. No installer or live Phoenix test is included.

## Credits and licence

Cloudz Softworks made the desktop identity and Settings changes on 1 January 2027. Sunbird contributors retain their original credit. The [EUPL 1.2](LICENSE) and [dated change notice](Source/PRIVATE-CHANGES.md) accompany the code. The product and publisher marks are separate assets.
