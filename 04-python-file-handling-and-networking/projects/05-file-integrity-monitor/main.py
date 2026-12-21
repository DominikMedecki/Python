import argparse
from pathlib import Path
from monitor import Monitor


def display(report):
    print(report["time"], report["name"], report["revision"], report["counts"])
    for f in report["findings"]:
        print(f["kind"], f["path"])
    for e in report["errors"]:
        print("ERROR", e["kind"], e["path"] or ".", e["message"])
    if not report["errors"] and not report["findings"]:
        print("No changes detected")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", type=Path, default=Path.home() / ".file-monitor")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("name")
    add.add_argument("root", type=Path)
    add.add_argument("--exclude", action="append", default=[])
    baseline = commands.add_parser("baseline")
    baseline.add_argument("name")
    baseline.add_argument("--replace", action="store_true")
    commands.add_parser("history").add_argument("name")
    scan = commands.add_parser("scan")
    targets = scan.add_mutually_exclusive_group(required=True)
    targets.add_argument("name", nargs="?")
    targets.add_argument("--all", action="store_true")
    commands.add_parser("watch").add_argument("--interval", required=True, type=float)
    commands.add_parser("dashboard")
    args = parser.parse_args()
    monitor = Monitor(args.state)
    try:
        if args.command == "dashboard":
            from dashboard import launch
            launch(monitor)
        elif args.command == "watch":
            from watch import watch
            try:
                watch(monitor, args.interval)
            except KeyboardInterrupt:
                print("Watch stopped")
        elif args.command == "add":
            monitor.add(args.name, args.root, args.exclude)
        elif args.command == "baseline":
            print("Approved", monitor.baseline(args.name, args.replace)["revision"])
        elif args.command == "history":
            reports = monitor.history(args.name)
            if not reports:
                print("No saved reports")
            for report in reports:
                display(report)
        else:
            failed = False
            for name in sorted(monitor.folders()) if args.all else [args.name]:
                try:
                    report = monitor.scan(name)
                    display(report)
                    failed |= bool(report["errors"])
                except (OSError, ValueError) as error:
                    failed = True
                    print(name, error)
            return int(failed)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())

