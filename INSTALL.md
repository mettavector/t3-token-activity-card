# Install T3 Usage Card

Use a private, persistent checkout on the computer where T3 records activity. Run as your normal user. Use one publisher per profile. Substitute your Python 3.11+ interpreter for python throughout.

## 1. Preflight

- Inspect the checkout before running it. Record the revision with `git rev-parse HEAD`. Check for an existing publisher and avoid duplicate schedules.
- Check `python --version`, `git --version`, `gh auth status --hostname github.com` and `t3 usage tokens --help`. Use GitHub CLI's stored login. Never copy credentials into files, tasks or chat.
- Run `python -B -m unittest`. These tests stay offline.
- Run `gh api user --hostname github.com --jq '[.login,.id] | @tsv'`. Save just that one line as UTF-8 text in account.txt in this checkout. Confirm the account owns an existing public LOGIN/LOGIN profile repo with a README on its default branch. Stop if the target is unclear or if t3-activity is already used by another process. Do not create a profile repo or broaden permissions automatically.

## 2. Preview privately

Copy card.example.toml to card.toml if missing. Offer the README checklist in one question, using saved settings when present. If the interface lacks checkboxes, accept a list such as `1, 4` (only those options enabled), `all`, `none` or `defaults` (the example settings). Wait for a clear response before editing. Map options 1 through 4 to `show_models`, `show_providers`, `show_cached_input` and `show_streak_star`, respectively. Keep all four Boolean keys. Rebuild the preview after any revision. At zero days the star leaves an empty space so the streak count stays aligned.

Run `python -EsB card.py` and open preview.svg locally. Show the preview, target account and planned README diff to the owner. Explain that the SVG and old revisions will be public. Obtain approval before publishing. Never commit account.txt, card.toml, preview.svg, status files, logs or local reports.

## 3. Publish

Run `python -EsB publish.py --initial` from the checkout. This checks the preview against a fresh render. If it changed, preview again. The publisher refuses a different existing image on initial setup.

Add this once to the profile README, replacing LOGIN in both places. Preserve unrelated changes and follow repository review rules.

```markdown
<p align="center">
  <a href="https://github.com/pingdotgg/t3code"><img src="https://raw.githubusercontent.com/LOGIN/LOGIN/t3-activity/activity.svg" width="100%" align="middle" alt="T3 Code activity over 90 complete UTC days" /></a><a href="https://github.com/mettavector/t3-usage-card"><img src="https://raw.githubusercontent.com/mettavector/t3-usage-card/main/footer.svg" width="100%" align="middle" alt="Made with t3-usage-card" /></a>
</p>
```

Verify the remote image with `gh api 'repos/LOGIN/LOGIN/contents/activity.svg?ref=t3-activity' --jq .sha` against `git hash-object preview.svg`. Check the README link and the rendered profile. GitHub may cache the last image.

## 4. Schedule locally

Use absolute paths for the interpreter and daily.py. Ensure the task PATH includes the directories of git, gh and t3. Use the same operating system account and home directory as the preview. Keep the checkout private and never auto-pull code before a scheduled run.

- **macOS** — Create a user LaunchAgent in ~/Library/LaunchAgents with a unique Label, ProgramArguments array containing the absolute Python path, -EsB and the absolute daily.py path, EnvironmentVariables containing PATH, and StartCalendarInterval with Hour 8 and Minute 17. Validate with plutil -lint. Bootstrap in the current gui domain and kickstart once. Check launchctl print for the exit code.
- **Linux** — Use a systemd user oneshot service with the same command and explicit PATH. Add a matching user timer with OnCalendar=*-*-* 08:17:00 and Persistent=true. Enable the timer with systemctl --user enable --now, start the service once and inspect the result and next firing.
- **Windows** — Use Task Scheduler under the logged-in user with no elevation. Set the program to the absolute python.exe path and arguments to -EsB followed by the quoted absolute daily.py path. Trigger daily at 08:17 local time and enable missed-start recovery. Run once and inspect Last Run Result and Next Run Time.

Verify the scheduled environment can locate the CLIs. A same-day success skips collection, so check status.json after the next UTC date change to confirm a genuinely unattended refresh. Record the installed schedule name and location for removal. A failed run leaves the last image in place and attempts a local alert via osascript, notify-send or msg. Verify notification availability separately. No email is sent.

## Changes and removal

Edit card.toml and preview again before making more data visible. Run `python -EsB publish.py --daily` to refresh. A failed refresh can be retried the same way. Check for missing providers, CLI version changes or a changed login before retrying. Never reset the source count just to bypass a failed check.

To uninstall, unload and remove only the installed schedule, remove the README embed and optionally remove the local checkout. Deleting the remote branch requires separate approval and cannot guarantee removal of cached or copied images.
