# Code signing policy

> **STATUS (2026-12-22): NOT ACTIVE — current releases are unsigned (`NotSigned`).**
> The SignPath Foundation application was submitted on 2026-11-26 and **not approved** on 2026-11-27 (SignPath cited insufficient public visibility/adoption: stars, forks, contributors, external references). The organization has not been created in SignPath.
> In addition, the current Q Ban 3D release includes proprietary `wg3d.dll` and PolyForm Noncommercial application code, which does not meet SignPath Foundation's current terms (OSI-approved license for all components; no proprietary code). This document is kept only as a **future signing-policy template**, not as a statement of current enrollment or approval. See `docs/code-signing.md` for the verified status and options.

**Target policy (not active): Free code signing provided by [SignPath.io](https://signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).**

## Scope

This policy covers the Windows artifacts built from this repository's 3D mainline:

- `whale3d.exe` (the SDL3/OpenGL desktop pet)
- `WhaleGirlPet-3D-Setup-<version>.exe` (the Inno Setup installer)
- the release ZIP that contains the signed `whale3d.exe`

The 2D PySide6 tree and its historical installers are archived and are not part of a new SignPath signing request unless this policy is explicitly extended.

## Team roles

| Role | Member | Responsibility |
|---|---|---|
| Author | [cnbprd](https://github.com/cnbprd) (repository owner) | May modify source and build scripts |
| Reviewer | [cnbprd](https://github.com/cnbprd) | Reviews changes from non-committers before merge |
| Approver | [cnbprd](https://github.com/cnbprd) | Approves each signing request for a release |

All team members must use multi-factor authentication for GitHub and SignPath. The project is maintained by its owner. The 3D engine is proprietary and kept in a private repository; the public default branch is an MIT historical archive with no 3D engine source. New application-layer code is source-available under PolyForm Noncommercial, with separate commercial licensing available on request.

## Build and metadata

- Release binaries are built from the private 3D engine plus the public application layer. The default branch does not contain engine source or 3D build scripts; historical MIT source remains available at the `v3.2.0-sprite` tag and earlier tags.
- The signed executable carries the product name `WhaleGirlPet`, product version `3.2.0.0`, file description `WhaleGirl desktop pet`, and original filename `whale3d.exe`.
- The Inno Setup installer uses product name `鲸鱼娘` and the same version as the release tag; its version metadata is set in `installer/whale3d.iss`.
- Signing order: sign `whale3d.exe` before packaging, compile the installer from the signed payload, then sign the installer and regenerate `.sha256`.

## Privacy

**This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it.**

The signed 3D core does not include telemetry, analytics, advertising, or a cloud account. Its only network surface is:

- the local loopback emotion bus (`udp://127.0.0.1:47832`), which never leaves the machine; and
- user-initiated links to GitHub Releases or the project page.

The historical 2D application contains optional cloud AI, weather, and update features; those are documented in `PRIVACY.md` and are not part of the 3D core signing scope.

## Release approval

Every SignPath signing request must be approved by the Approver before the signed asset is uploaded. Unsigned artifacts must not be described as signed. Verification uses `Get-AuthenticodeSignature` and the adjacent `.sha256` file.
