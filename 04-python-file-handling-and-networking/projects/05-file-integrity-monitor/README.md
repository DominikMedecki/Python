# File Integrity Monitor

Compare regular files in local folders against an approved snapshot. Each scan reads file contents in 1 MiB chunks and compares SHA-256 hashes by relative path. A same-size edit counts as a modification. A rename normally appears as a deletion and an addition.

## Setup

Use Python 3.12 or newer with Tkinter for the dashboard and desktop alerts. No pip packages or network services are required. Open a terminal in this project folder.

~~~bash
python -m unittest -v
python main.py --help
~~~

Tests use temporary directories. Before publication, 11 tests passed and the desktop test was skipped because the test environment had no display.

## Demo

Start with a fresh folder and an unused monitor name. The first scan should say “No changes detected”.

~~~powershell
New-Item -ItemType Directory fim-demo -ErrorAction Stop
Set-Content fim-demo/edit.txt "blue"
Set-Content fim-demo/remove.txt "old"
python main.py add demo .\fim-demo --exclude "*.tmp" --exclude "cache"
python main.py baseline demo
python main.py scan demo

Set-Content fim-demo/add.txt "new"
Set-Content fim-demo/edit.txt "gold"
Remove-Item -LiteralPath fim-demo/remove.txt
python main.py scan demo
~~~

Expected findings in path order

~~~text
ADDED add.txt
MODIFIED edit.txt
DELETED remove.txt
~~~

## Daily use

~~~powershell
python main.py add docs "D:\My Documents" --exclude "build" --exclude "logs/*.log"
python main.py baseline docs
python main.py scan --all
python main.py history demo
python main.py watch --interval 60
~~~

Names start with a lowercase ASCII letter and contain up to 40 lowercase letters, digits, underscores or hyphens. Use a new name for a new path. Run add again with the same name and path to replace the entire exclusion list. Quote patterns. Matching uses case-sensitive fnmatch rules. A pattern without / matches any single file or directory name at any depth. Patterns containing / match the complete root-relative path with forward slashes. The * wildcard can span separators, ? matches one character and [abc] matches one listed character. Matching directories are pruned. Changing the list requires a fresh baseline.

Watch runs one pass over all configured folders, then waits the selected number of seconds before starting another. Use Ctrl+C to stop. Run one watcher per state folder. A new or changed finding triggers console output and a five-second Tk popup where available. Unchanged findings stay in each report. A resolved finding can alert again. Alert memory resets on restart. Errors are printed separately.

## Dashboard and approval

~~~powershell
python main.py dashboard
~~~

Configure at least one folder with add first. Select a folder and choose **Scan Now**. The header shows the current revision and latest result. Select a UTC timestamp to inspect an earlier report. Toggle Added, Modified, Deleted and Errors to filter it. Refresh reloads reports saved by the CLI.

Choose **Review baseline** to see all proposed differences, exclusions, skipped paths, the full file list and a SHA-256 fingerprint of the proposed snapshot. **Approve snapshot** asks for confirmation and rechecks the proposal. If it changed, review again. Scan again after approval to verify a clean result. The previous report still refers to the previous revision.

The CLI command `python main.py baseline demo --replace` explicitly approves a replacement without the interactive preview. Use it only after checking the folder. Scans and watch never approve changes.

## Storage and limitations

State defaults to ~/.file-monitor. For custom storage put `--state D:\MonitorState` before the command on every invocation. Keep state outside every monitored folder. The configuration is config.json. Each name has baseline.json, revisions/<revision>.json and history/<timestamp>-<id>.json. Writes replace individual JSON files atomically. Use a single writer for configuration and approvals. Restore missing or corrupt state from trusted backups. No reports are expected before the first scan.

A scan reports differences from an approved snapshot. It cannot determine whether a change was malicious. Protect the baseline and reports with trusted storage and access controls. Someone who can rewrite the baseline can hide changes. Hashing does not check permissions or timestamps. Scanning is sequential, so files changing during a pass may require another scan. Use a quiet folder for approval.

Symbolic links, junctions and special files are skipped. Unreadable files and incomplete directory listings produce errors. Missing entries under inaccessible paths are withheld from deletion results. An incomplete snapshot cannot be approved. Reports accumulate locally until you archive them.

## Version history

| Version | Features |
| --- | --- |
| 1.0 | Recursive hashing, baseline creation and stable comparisons |
| 2.0 | Named folders, exclusions, scan errors and atomic JSON history |
| 3.0 | Interval monitoring and deduplicated alerts |
| 4.0 | Tk dashboard, snapshot review, revalidation and revision archives |

The CLI and dashboard share monitor.py. Scheduling and popup handling live in watch.py. Tests cover the CLI, shared logic and desktop workflow.
