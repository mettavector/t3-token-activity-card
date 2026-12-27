# Install T3 Token Activity Card

Use a private, persistent checkout on the computer where T3 records activity. Run as your normal user. Use one publisher per profile. Run commands from the checkout root. Replace `python3` with your Python 3.11+ interpreter if needed. For publishing, install Git and GitHub CLI, sign in to github.com and create a public profile repository with a README if you do not already have one.

## Guided first install

Choose this path or the numbered manual steps below. Run `python3 -EsB setup_card.py` in a fresh checkout without card.toml, account.txt or status.json. Enter selects 365 days with providers, cached input percentage and the star. Type `90` for a simple card or `c` to customize. In the terminal wizard, use numbers separated by spaces or commas, or press Enter for no extras.

Open the preview and check for an existing publisher. Type the exact requested repository name to save settings and publish. After publication, add the printed link once to your README and continue at step 4. The wizard never edits your README or creates a schedule. For a local preview only, use `--preview-only` (overwrites preview.svg). If publication fails after settings are saved, verify the remote branch and preview before retrying step 3. For existing installations, see [Changes and removal](#changes-and-removal).

## 1. Manual preflight

- Inspect the checkout before running it. Record the revision with `git rev-parse HEAD`. Check for an existing publisher and avoid duplicate schedules.
- Check `python3 --version`, `git --version`, `gh auth status --hostname github.com` and `t3 usage tokens --help`. Use GitHub CLI's stored login. Never copy credentials into files, tasks or chat.
- Run `python3 -B -m unittest`. These tests stay offline.
- Run `gh api user --hostname github.com --jq '[.login,.id] | @tsv'`. Save just that one line as UTF-8 text in account.txt in this checkout. Confirm the account owns an existing public LOGIN/LOGIN profile repo with a README on its default branch. Stop if the target is unclear or if t3-activity is already used by another process. Do not create a profile repo or broaden permissions automatically.

## 2. Preview privately

Copy card.example.toml to card.toml if missing. Set `window_days` to 90 or 365 based on the user’s choice. Older configs default to 90. If using an agent, offer the README checklist in one question, using saved settings when present. If the interface lacks checkboxes, accept a list such as `1, 4` (only those options enabled), `all`, `none` or `defaults` (the example settings). Wait for a clear response before editing. Map options 1 through 4 to `show_models`, `show_providers`, `show_cached_input` and `show_streak_star`, respectively. Keep all four Boolean keys. Rebuild the preview after any revision. At zero days the star leaves an empty space so the streak count stays aligned.

The generator needs recorded token usage within the selected period ending yesterday UTC. It rejects pending access requests, malformed or skipped records and reports with no usable sources. Missing sources can leave gaps.

Run `python3 -EsB card.py` and open preview.svg locally. Show the preview, target account and planned README diff to the owner. Explain that the SVG and old revisions will be public. Obtain approval before publishing. Never commit account.txt, card.toml, preview.svg, status files, logs or local reports.

## 3. Publish

Run `python3 -EsB publish.py --initial` from the checkout. This checks the preview against a fresh render. If it changed, preview again. The publisher refuses a different existing image on initial setup.

The [generator](https://github.com/mettavector/t3-token-activity-card) includes its credit inside the SVG. Remove the separate footer image when upgrading. Add this once to the profile README, replacing LOGIN in both places. Preserve unrelated changes and follow repository review rules.

```markdown
<p align="center">
  <a href="https://github.com/mettavector/t3-token-activity-card"><img src="https://raw.githubusercontent.com/LOGIN/LOGIN/t3-activity/activity.svg" width="100%" align="middle" alt="T3 Token Activity Card repository — T3 Code activity over the selected UTC window" /></a>
</p>
```

Verify the remote image with `gh api 'repos/LOGIN/LOGIN/contents/activity.svg?ref=t3-activity' --jq .sha` against `git hash-object preview.svg`. Check the README link and the rendered profile. GitHub may cache the last image.

## 4. Schedule a T3 Code automation

Check T3 automations and local OS schedules for this profile. Keep a working schedule in place. If one is broken, diagnose it before replacing it. Never run two publishers for the same profile.

For a new install, create a recurring automation in T3 Code on the machine that holds the usage data. Schedule it for every morning, including weekends. Use the same account and CLI paths as the preview. Replace both paths in this task prompt with verified absolute paths and adapt quoting to the local shell.

```text
Run only "/absolute/path/to/python" -EsB "/absolute/path/to/publish.py" --daily
from the installed checkout. Do not pull code, edit settings or create another
schedule. If the command succeeds, send no alert. If it fails or cannot run,
tell me the T3 Token Activity Card refresh failed. Keep logs and usage data private.
```

Verify the automation is enabled and confirm its next run time. Record its name for removal. Check status.json after the first scheduled run following a UTC date change. A same-day run can skip collection. If T3 cannot schedule the refresh, ask before switching to an OS scheduler.

### Optional OS scheduler

Use this option only when requested. It runs Python directly without a recurring agent turn.

Use absolute paths for the interpreter and daily.py. Ensure the task PATH includes the directories of git, gh and t3. Use the same operating system account and home directory as the preview. Keep the checkout private and never auto-pull code before a scheduled run.

- **macOS** — Create a user LaunchAgent in ~/Library/LaunchAgents with a unique Label, ProgramArguments array containing the absolute Python path, -EsB and the absolute daily.py path, EnvironmentVariables containing PATH, and StartCalendarInterval set to run every morning. Validate with plutil -lint. Bootstrap in the current gui domain and kickstart once. Check launchctl print for the exit code.
- **Linux** — Use a systemd user oneshot service with the same command and explicit PATH. Add a matching user timer with OnCalendar set to run every morning and Persistent=true. Enable the timer with systemctl --user enable --now, start the service once and inspect the result and next firing.
- **Windows** — Use Task Scheduler under the logged-in user with no elevation. Set the program to the absolute python.exe path and arguments to -EsB followed by the quoted absolute daily.py path. Trigger every morning and enable missed-start recovery. Run once and inspect Last Run Result and Next Run Time.

Verify the scheduled environment can locate the CLIs. A same-day success skips collection, so check status.json after the next UTC date change to confirm a genuinely unattended refresh. Record the installed schedule name and location for removal. If the publisher exits unsuccessfully, daily.py attempts a local alert via osascript, notify-send or msg. Verify notification availability separately. No email is sent.

## Changes and removal

Pause scheduled updates before changing card.toml. Run `python3 -EsB card.py` to preview the saved settings. After review, run `python3 -EsB publish.py --daily` and resume the schedule. Unlike initial setup, daily refresh renders directly from the saved settings without checking preview.svg. It requires the existing t3-activity branch and skips a successful same-day update with unchanged options. It stops if fewer sources report success than on the previous successful run. A failed refresh can be retried the same way. Check for missing providers, CLI version changes or a changed login before retrying. Never reset the source count just to bypass a failed check.

To uninstall, delete the T3 automation or remove only the OS schedule installed for this card, remove the README embed and optionally remove the local checkout. Deleting the remote branch requires separate approval and cannot guarantee removal of cached or copied images.
