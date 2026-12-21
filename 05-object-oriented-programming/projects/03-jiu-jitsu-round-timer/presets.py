"""Named sessions stored beside the application."""
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from timer import Block


@dataclass
class Session:
    blocks: list[Block]
    ready: int = 0
    warning: int = 5

    def __post_init__(self):
        if not self.blocks:
            raise ValueError("Add at least one block.")
        if type(self.ready) is not int or self.ready < 0:
            raise ValueError("Get-ready seconds must be zero or more.")
        if type(self.warning) is not int or self.warning < 1:
            raise ValueError("Warning seconds must be at least one.")


class Library:
    def __init__(self, path=Path(__file__).with_name("presets.json")):
        self.path = path
        self.items = {}
        self.reload()

    def reload(self):
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8-sig"))
            items = {}
            for name, data in raw.items():
                if not name.strip():
                    raise ValueError("Missing preset name")
                blocks = [Block(**b) for b in data["blocks"]]
                items[name] = Session(blocks, data["ready"], data["warning"])
        except FileNotFoundError:
            items = {}
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            raise ValueError(f"Invalid presets.json. File preserved. Repair it before saving.\n{error}") from error
        self.items = items

    def change(self, name, session=None, old=None):
        self.reload()
        updated = self.items.copy()
        if old is not None:
            del updated[old]
        if session is not None:
            if not name.strip() or name in updated:
                raise ValueError("Choose a unique, non-empty name.")
            updated[name] = session
        data = json.dumps({k: asdict(v) for k, v in updated.items()}, indent=2)
        with NamedTemporaryFile("w", dir=self.path.parent, delete=False) as file:
            file.write(data)
        Path(file.name).replace(self.path)
        self.items = updated

