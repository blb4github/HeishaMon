# Manual firmware builds on this fork

The **Build binary** workflow runs only on demand. In GitHub Actions:

1. Select **Build binary**, then **Run workflow**.
2. Select **master** as the workflow branch.
3. Enter the firmware branch, tag or exact commit SHA in **source_ref**.
4. Choose **ESP32-S3** (Large, default), **ESP8266** (Small), or **Both**.
5. Start the workflow and download its firmware artifact after a successful run.

The checked-out firmware is labelled `Alpha-<commit>`, and each OTA binary
includes its MD5 in its filename. Artifacts expire after seven days; download
anything you want to keep. This workflow does not publish releases, update
nightly assets, open PRs, or write to the repository.

Rules engine tests on master already run only for relevant paths on PRs or
manually. The stale workflow is already manual. GPIO integration and 255-slot
prototype workflows are absent from master.

**Existing branches:** changing master does not rewrite workflows in older
branches. Those branches may still trigger their old push/PR/tag builds or
prototype checks. Before pushing to an existing firmware test branch, port
the new CI-only workflow changes to that branch (without merging unrelated
firmware changes). To build an existing branch without changing it, dispatch
the master workflow using its source_ref input. Repository owners can disable
obsolete workflow registrations in Actions if desired; do not disable Build
binary itself if manual builds are wanted.

The ESP32 platform, FQBN and eModbus revision match the established test
firmware workflow. ESP8266 retains the existing FQBN.
