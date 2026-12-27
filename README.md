# T3 Usage Card

Show your last 90 days of [T3 Code](https://github.com/pingdotgg/t3code) activity on your GitHub profile. The card refreshes locally and publishes a single SVG without absolute token counts. This project is unofficial and independent of T3 Tools, Inc.

<p align="center">
  <a href="https://github.com/pingdotgg/t3code"><img src="example.svg" width="100%" align="middle" alt="Sample heatmap showing 90 days of synthetic agent activity and an 18-day streak" /></a><a href="https://github.com/mettavector/t3-usage-card"><img src="footer.svg" width="100%" align="middle" alt="Made with t3-usage-card" /></a>
</p>

This preview uses synthetic data with all four extras enabled. Click the card to visit T3 Code.

<details>
<summary>See the default card with just the heatmap, active days and streaks</summary>

<p align="center">
  <a href="https://github.com/pingdotgg/t3code"><img src="example-default.svg" width="100%" align="middle" alt="Default T3 Usage Card with synthetic activity" /></a><a href="https://github.com/mettavector/t3-usage-card"><img src="footer.svg" width="100%" align="middle" alt="Made with t3-usage-card" /></a>
</p>

</details>

## Install with one prompt

You need an existing public GitHub profile repository, Python 3.11+, Git, authenticated GitHub CLI and the T3 CLI. Paste this into a coding agent on the computer where you use T3 Code.

```text
Install https://github.com/mettavector/t3-usage-card for my GitHub profile.
Inspect the source and follow INSTALL.md. Keep my raw usage data private.

Ask me “Which extras should appear on your public card?” Use a multi-select
checklist if available. Otherwise, let me reply with numbers, all, none
or defaults. Start with my saved choices or these first-install defaults.

[ ] 1. Model names and token shares
[ ] 2. Provider names and token shares
[ ] 3. Percentage of input served from cache
[ ] 4. Flat gold star beside an active streak (blank space at zero)

Always show the heatmap, active days and streaks. Wait for my choices,
then show me a local preview. Let me revise it and confirm the destination
and design before publishing. Link the image to https://github.com/pingdotgg/t3code.
Use the two adjacent linked images in INSTALL.md to keep the credit clickable.
Schedule a daily morning refresh on this computer, alert me only on failure, and verify the published image and schedule.
```

[Manual installation and removal](INSTALL.md) · [Display options](card.example.toml) · [T3 usage documentation](https://github.com/pingdotgg/t3code/blob/main/docs/user/usage.md)

## How it works

Python reads a local T3 token report and draws a self-contained SVG. Git publishes only activity.svg on a dedicated branch of your existing profile repository. The README joins the activity image to a static credit strip so each has its own link. A native scheduler runs Python locally with no recurring AI calls or hosted runner.

- Each square represents one of the last 90 complete UTC days on this machine. Brighter blues mean higher token volume relative to other active days. Empty squares mean no recorded activity.
- The current streak ends yesterday UTC. Both streaks are limited to the displayed window.
- Shares include cached input, cache creation, uncached input and output. Reasoning is already included in output. The cache percentage uses all input as its denominator. Unrecognized categories and those outside the top three appear as Other.
- T3 may include local provider sessions outside its UI. Activity does not measure productivity, spending or remaining quota.

**Privacy** — Public images and prior revisions reveal work patterns and any enabled breakdowns. The renderer excludes absolute token counts, prompts, paths and arbitrary model labels. Hiding a field later does not erase earlier commits.

## Compatibility

Python 3.11+, Git, GitHub CLI and a working T3 CLI with UTC token report contract v6. Tested locally on macOS. Linux and Windows scheduling instructions are experimental. Desktop notifications are best effort and require an active session. A machine that never wakes cannot report a missed run.

Run `python -B -m unittest` for offline tests, including a disposable local Git remote. Run `python -B example.py` to regenerate the synthetic previews.
