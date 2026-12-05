"""Trouve le chemin complet de uvx, meme juste apres une installation (PATH pas encore a jour)."""
import glob
import os
import shutil
from pathlib import Path


def find_uvx():
    hit = shutil.which("uvx")
    if hit:
        return str(Path(hit).resolve())
    home = Path.home()
    candidates = [
        home / ".local" / "bin" / "uvx",
        home / ".local" / "bin" / "uvx.exe",
        home / ".cargo" / "bin" / "uvx",
        home / ".cargo" / "bin" / "uvx.exe",
        Path("/opt/homebrew/bin/uvx"),
        Path("/usr/local/bin/uvx"),
    ]
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidates += [Path(p) for p in glob.glob(os.path.join(local, "Microsoft", "WinGet", "Packages", "astral-sh.uv_*", "uvx.exe"))]
        candidates.append(Path(local) / "Microsoft" / "WinGet" / "Links" / "uvx.exe")
    for c in candidates:
        if c.exists():
            return str(c)
    return None


if __name__ == "__main__":
    print(find_uvx() or "introuvable")
