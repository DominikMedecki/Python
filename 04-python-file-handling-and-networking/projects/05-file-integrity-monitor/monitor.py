import hashlib
import json
import re
import stat
from datetime import datetime, timezone
from fnmatch import fnmatchcase
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4


def digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            hasher.update(chunk)
    return hasher.hexdigest()


def compare(old, new, unknown=()):
    findings = []
    for path in sorted(old.keys() | new.keys()):
        if path not in old:
            kind = "ADDED"
        elif path not in new:
            if any(not p or path == p or path.startswith(p + "/") for p in unknown):
                continue
            kind = "DELETED"
        elif old[path] != new[path]:
            kind = "MODIFIED"
        else:
            continue
        findings.append(dict(kind=kind, path=path, before=old.get(path), after=new.get(path)))
    return findings


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
    try:
        temp.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf8")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def read_json(path, validate):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if validate(data):
            return data
    except OSError as error:
        raise ValueError(f"Cannot read {path}: {error}") from error
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    raise ValueError(f"Invalid JSON or unexpected data in {path}")


def valid_name(name):
    return (bool(re.fullmatch("[a-z][a-z0-9_-]{0,39}", name))
            and not re.fullmatch("con|prn|aux|nul|com[1-9]|lpt[1-9]", name))


def valid_folder(folder):
    rules = folder["exclude"]
    return (Path(folder["root"]).is_absolute() and isinstance(rules, list)
            and all(isinstance(s, str) and s for s in rules))


def valid_baseline(data):
    return (valid_folder(data) and re.fullmatch("[0-9a-f]{32}", data["revision"])
            and all(re.fullmatch("[0-9a-f]{64}", h) for h in data["files"].values()))


KINDS = ("ADDED", "MODIFIED", "DELETED")


def counts(findings):
    return {kind: sum(f["kind"] == kind for f in findings) for kind in KINDS}


def valid_report(data, name):
    datetime.fromisoformat(data["time"])
    return (data["name"] == name and re.fullmatch("[0-9a-f]{32}", data["revision"])
            and isinstance(data["findings"], list) and isinstance(data["errors"], list)
            and all(f["kind"] in KINDS and isinstance(f["path"], str)
                    for f in data["findings"])
            and all(e["kind"] in ("FILE", "DIRECTORY", "ENTRY")
                    and isinstance(e["path"], str) and isinstance(e["message"], str)
                    for e in data["errors"])
            and data["counts"] == counts(data["findings"]))


def snapshot(folder):
    root = Path(folder["root"])
    files, errors, unknown = {}, [], set()

    def failure(kind, path, error):
        unknown.add(path)
        errors.append(dict(kind=kind, path=path, message=str(error)))

    def visit(directory, prefix):
        try:
            children = sorted(directory.iterdir())
        except OSError as error:
            failure("DIRECTORY", prefix, error)
            return
        for child in children:
            path = child.relative_to(root).as_posix()
            if any(fnmatchcase(path if "/" in rule else child.name, rule)
                   for rule in folder["exclude"]):
                continue
            try:
                mode = child.lstat().st_mode
                if stat.S_ISLNK(mode) or child.is_junction():
                    unknown.add(path)
                elif stat.S_ISDIR(mode):
                    visit(child, path)
                elif stat.S_ISREG(mode):
                    try:
                        files[path] = digest(child)
                    except OSError as error:
                        failure("FILE", path, error)
                else:
                    unknown.add(path)
            except OSError as error:
                failure("ENTRY", path, error)

    if root.is_symlink() or root.is_junction() or root.resolve() != root:
        raise ValueError("Monitored root changed to a link")
    visit(root, "")
    return files, errors, unknown


class Monitor:
    def __init__(self, state):
        self.state = Path(state).resolve()
        self.config = self.state / "config.json"

    def folders(self):
        return read_json(self.config, lambda d: bool(d) and all(
            valid_name(n) and valid_folder(f) for n, f in d.items()))

    def folder(self, name):
        folders = self.folders()
        if name not in folders:
            raise ValueError(f"Unknown folder: {name}")
        folder = folders[name]
        if self.state.is_relative_to(Path(folder["root"]).resolve()):
            raise ValueError("Storage must be outside the monitored folder")
        return folder

    def add(self, name, root, rules=()):
        root = Path(root).absolute()
        if not valid_name(name) or not all(rules):
            raise ValueError("Use a lowercase folder name and nonempty exclusions")
        if root.is_symlink() or root.is_junction() or not root.is_dir():
            raise ValueError("Choose an existing directory, not a link")
        root = root.resolve()
        if self.state.is_relative_to(root):
            raise ValueError("Storage must be outside the monitored folder")
        folders = self.folders() if self.config.exists() else {}
        if name in folders and folders[name]["root"] != str(root):
            raise ValueError("Use a new name for a different directory")
        folders[name] = dict(root=str(root), exclude=list(rules))
        write_json(self.config, folders)

    def active(self, name):
        self.folder(name)
        return read_json(self.state / name / "baseline.json", valid_baseline)

    def review(self, name):
        folder = self.folder(name)
        path = self.state / name / "baseline.json"
        old = self.active(name) if path.exists() else None
        files, errors, skipped = snapshot(folder)
        if errors:
            raise ValueError(f"Incomplete snapshot: {errors}")
        data = dict(folder, files=files)
        fingerprint = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
        return dict(data=data, fingerprint=fingerprint,
                    previous=old["revision"] if old else None,
                    changes=compare(old["files"] if old else {}, files),
                    skipped=sorted(skipped))

    def approve(self, name, proposal):
        if self.review(name) != proposal:
            raise ValueError("Snapshot or baseline changed. Review the new snapshot before approving.")
        directory = self.state / name
        path = directory / "baseline.json"
        if proposal["previous"]:
            old = self.active(name)
            if old["revision"] != proposal["previous"]:
                raise ValueError("Baseline changed. Review again.")
            write_json(directory / "revisions" / (old["revision"] + ".json"), old)
        elif path.exists():
            raise ValueError("Baseline already created. Review again.")
        data = dict(proposal["data"], revision=uuid4().hex)
        write_json(path, data)
        return data

    def baseline(self, name, replace=False):
        proposal = self.review(name)
        if proposal["previous"] and not replace:
            raise ValueError("Baseline exists. Use --replace to approve replacement")
        return self.approve(name, proposal)

    def scan(self, name):
        folder = self.folder(name)
        baseline = self.active(name)
        if any(folder[k] != baseline[k] for k in ("root", "exclude")):
            raise ValueError("Folder or exclusions changed. Create a new baseline")
        files, errors, unknown = snapshot(folder)
        findings = compare(baseline["files"], files, unknown)
        now = datetime.now(timezone.utc)
        report = dict(name=name, time=now.isoformat(), revision=baseline["revision"],
                      findings=findings, counts=counts(findings), errors=errors)
        filename = now.strftime("%Y%m%dT%H%M%S%f") + "-" + uuid4().hex + ".json"
        write_json(self.state / name / "history" / filename, report)
        return report

    def history(self, name):
        self.folder(name)
        directory = self.state / name / "history"
        if not directory.exists():
            return []
        return [read_json(p, lambda d: valid_report(d, name))
                for p in sorted(directory.iterdir(), reverse=True) if p.suffix == ".json"]
