"""Detection de Robot Structural Analysis sur Windows : installations, executable lance par COM,
DLL d'interop RobotOM a utiliser, processus en cours. Bibliotheque standard uniquement."""
import glob
import os
import re
import subprocess
import sys
from pathlib import Path

IS_WIN = sys.platform == "win32"
if IS_WIN:
    import winreg

# Version interne de robot.exe -> annee commerciale
MAJOR_TO_YEAR = {33: 2020, 34: 2021, 35: 2022, 36: 2023, 37: 2024, 38: 2025, 39: 2026, 40: 2027}
TESTED_YEARS = {2024, 2026}  # 2024 : teste avec ce skill ; 2026 : teste par l'auteur du serveur

PROGRAM_FILES = os.environ.get("ProgramFiles", r"C:\Program Files")
EXE_GLOBS = [
    os.path.join(PROGRAM_FILES, "Autodesk", "Robot Structural Analysis Professional *", "Exe", "robot.exe"),
    os.path.join(PROGRAM_FILES, "Autodesk", "Autodesk Robot Structural Analysis Professional *", "System", "Exe", "robot.exe"),
    os.path.join(PROGRAM_FILES, "Autodesk", "Autodesk Robot Structural Analysis Professional *", "Exe", "robot.exe"),
]


def file_version(path):
    """Version de fichier d'un .exe/.dll (via PowerShell, pour rester en bibliotheque standard)."""
    if not IS_WIN:
        return None
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command", f"(Get-Item -LiteralPath '{path}').VersionInfo.FileVersion"],
            capture_output=True, text=True, timeout=20,
        )
        # certaines DLL/EXE notent la version avec des virgules : "34,0,0,7777"
        return re.sub(r"\s*,\s*", ".", r.stdout.strip()) or None
    except Exception:
        return None


def year_of(version):
    m = re.match(r"(\d+)\.", version or "")
    return MAJOR_TO_YEAR.get(int(m.group(1))) if m else None


def year_from_path(path):
    m = re.search(r"Professional (\d{4})", path or "")
    return int(m.group(1)) if m else None


def installations():
    """[{'exe': ..., 'year': 2024, 'version': '37.0.0.10095', 'interop': ... ou None}]"""
    out, seen = [], set()
    if not IS_WIN:
        return out
    for pattern in EXE_GLOBS:
        for exe in glob.glob(pattern):
            key = os.path.normcase(os.path.abspath(exe))
            if key in seen:
                continue
            seen.add(key)
            version = file_version(exe)
            interop = os.path.join(os.path.dirname(exe), "Interop.RobotOM.dll")
            out.append({
                "exe": exe,
                "version": version,
                "year": year_of(version) or year_from_path(exe),
                "interop": interop if os.path.exists(interop) else None,
            })
    return sorted(out, key=lambda i: i["year"] or 0)


def com_target():
    """Executable que lance 'Robot.Application' (le seul ProgID de Robot, sans numero de version)."""
    if not IS_WIN:
        return None
    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r"Robot.Application\CLSID") as k:
            clsid = winreg.QueryValueEx(k, "")[0]
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, rf"CLSID\{clsid}\LocalServer32") as k:
            raw = winreg.QueryValueEx(k, "")[0]
    except OSError:
        return None
    raw = raw.strip()
    if raw.startswith('"'):
        return raw[1:].split('"')[0]
    m = re.match(r"(.+?\.exe)", raw, re.I)
    return m.group(1) if m else raw


def chosen_installation():
    """L'installation que Windows lancera via COM, avec sa DLL d'interop. None si COM n'est pas enregistre."""
    target = com_target()
    if not target:
        return None
    t = os.path.normcase(os.path.abspath(target))
    for inst in installations():
        if os.path.normcase(os.path.abspath(inst["exe"])) == t:
            return inst
    interop = os.path.join(os.path.dirname(target), "Interop.RobotOM.dll")
    version = file_version(target) if os.path.exists(target) else None
    return {"exe": target, "version": version, "year": year_of(version) or year_from_path(target),
            "interop": interop if os.path.exists(interop) else None}


def running_robot():
    if not IS_WIN:
        return []
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-Process robot -ErrorAction SilentlyContinue | ForEach-Object { $_.Path }"],
            capture_output=True, text=True, timeout=20,
        )
        return [line.strip() for line in r.stdout.splitlines() if line.strip()]
    except Exception:
        return []


if __name__ == "__main__":
    for i in installations():
        print(i)
    print("COM ->", com_target())
    print("choisi ->", chosen_installation())
    print("en cours ->", running_robot())
