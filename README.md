# T3 Token Activity Card

Show your last 90 or 365 days of [T3 Code](https://github.com/pingdotgg/t3code) activity on your GitHub profile. Generate a heatmap and streaks locally, then optionally publish a single SVG and schedule daily refreshes. Absolute token counts stay private. This project is unofficial and independent of T3 Tools, Inc.

![Yearly example with synthetic activity, providers, cache percentage and streak star](example-year.svg)

## Make this card locally

With Git, Python 3.11+ and a T3 CLI that reports activity in the last 365 complete UTC days, run these commands in a private directory. No AI, GitHub login or third-party Python packages are needed for the preview.

```sh
git clone https://github.com/mettavector/t3-token-activity-card.git
cd t3-token-activity-card
python3 -EsB setup_card.py --yearly --preview-only
```

Open `preview.svg` locally. Each preview replaces this file. The example above uses synthetic data.

- **Customize privately** — Run `python3 -EsB setup_card.py --preview-only`. Press Enter for the yearly layout, type `90` for the simple layout or `c` to choose the window and extras.
- **Publish for the first time** — Run `python3 -EsB setup_card.py` and select your layout again. Preview-only choices are temporary. The wizard checks GitHub on request and asks you to confirm the repository before it publishes.
- **Finish setup** — Add the printed image link to your profile README. For automatic updates, [set up a schedule](INSTALL.md#4-schedule-a-t3-code-automation). The wizard does neither step for you.

Already installed? [Change your saved settings](INSTALL.md#changes-and-removal).

<details>
<summary>90 days with all four extras</summary>

<p align="center">
  <a href="https://github.com/mettavector/t3-token-activity-card"><img src="example.svg" width="100%" align="middle" alt="T3 Token Activity Card repository — Sample heatmap showing 90 days of synthetic agent activity and an 18-day streak" /></a>
</p>

</details>

<details>
<summary>See the simple 90-day card with just the heatmap, active days and streaks</summary>

<p align="center">
  <a href="https://github.com/mettavector/t3-token-activity-card"><img src="example-default.svg" width="100%" align="middle" alt="T3 Token Activity Card repository — Simple 90-day T3 Token Activity Card with synthetic activity" /></a>
</p>

</details>

## Install with one prompt

You need an existing public GitHub profile repository, Python 3.11+, Git, authenticated GitHub CLI and the T3 CLI. Paste this into T3 Code on the computer where you use T3 Code.

```text
Install https://github.com/mettavector/t3-token-activity-card for my GitHub profile.
Inspect the source and follow the numbered manual steps in INSTALL.md. Keep my raw usage data private.

Use the included Python generator. Ask me to choose 90 or 365 days. In the yearly view,
models and providers appear independently below the calendar.
Ask me “Which extras should appear on your public card?” Use a multi-select
checklist if available. Otherwise, let me reply with numbers, all, none
or defaults. Use saved settings when present. For a new install, offer
the yearly preset (365 days with 2, 3 and 4) or the manual defaults
(90 days with no extras).

[ ] 1. Model names and token shares
[ ] 2. Provider names and token shares
[ ] 3. Percentage of input served from cache
[ ] 4. Flat gold star beside an active streak (blank space at zero)

Always show the heatmap, active days and streaks. Wait for my choices,
then show me a local preview. Let me revise it and confirm the destination
and design before publishing. Link the image to https://github.com/mettavector/t3-token-activity-card.
Use the single image in INSTALL.md. Remove any previous separate credit strip.
Check for an existing refresh schedule first. If one exists, keep it and
verify it. Otherwise, create a T3 Code automation to run publish.py --daily
every morning on this computer, following INSTALL.md.
If T3 scheduling is unavailable, ask before using an OS scheduler.
Verify the published image and next run time. Alert me only on failure.
```

[Manual installation and removal](INSTALL.md) · [Display options](card.example.toml) · [T3 usage documentation](https://github.com/pingdotgg/t3code/blob/main/docs/user/usage.md)

## How it works

Python reads a local T3 token report and draws a self-contained SVG. Git publishes only activity.svg on a dedicated branch of your existing profile repository. The credit is part of the same image. The setup prompt asks the agent to create a T3 Code automation for new installs. Each run can consume agent tokens. If you prefer zero recurring AI calls, choose the optional OS scheduler in [INSTALL.md](INSTALL.md#optional-os-scheduler).

- Each square represents one complete UTC day in the chosen window on this machine. Brighter blues mean higher token volume relative to other active days. Empty squares mean no recorded activity. Missing history and inactive days look the same.
- The window ends yesterday UTC. If yesterday has no activity, the current streak is zero. Both streaks are limited to the displayed window.
- Shares include cached input, cache creation, uncached input and output. Reasoning is already included in output. The cache percentage divides cached input by all input, including cache creation. A dash means there was no input. Shares are rounded independently. Unrecognized categories and those outside the top three appear as Other.
- T3 may include local provider sessions outside its UI. Activity does not measure productivity, spending or remaining quota.

**Privacy** — Public images and prior revisions reveal work patterns and any enabled breakdowns. The renderer excludes absolute token counts, prompts, paths and arbitrary model labels. Hiding a field later does not erase earlier commits.

## Compatibility

Rendering requires Python 3.11+ and a T3 CLI with UTC token report contract v6. Publishing also requires Git, authenticated GitHub CLI and a writable public profile repository with a README. The macOS LaunchAgent has been tested locally. The T3 automation instructions still need an unattended run to confirm end-to-end operation. Linux and Windows scheduling instructions are experimental. Desktop notifications are best effort and require an active session. A machine that never wakes cannot report a missed run.

Run `python3 -B -m unittest` for offline tests, including a disposable local Git remote. Run `python3 -B example.py` to regenerate the synthetic previews.
