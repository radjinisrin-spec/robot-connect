"""Diagnostic de la connexion Claude Code <-> Robot Structural Analysis (robot-structural-mcp).
Bibliotheque standard uniquement."""
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from find_uvx import find_uvx
from robot_info import IS_WIN, TESTED_YEARS, chosen_installation, installations, running_robot

OK, KO, WARN = "[OK]", "[--]", "[!!]"
PACKAGE = "robot-structural-mcp"
NAME = "robot"


def cached_versions(uvx):
    uv = Path(uvx).with_name("uv.exe" if uvx.lower().endswith(".exe") else "uv")
    try:
        cache = subprocess.run([str(uv), "cache", "dir"], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return None
    if not cache or not Path(cache).exists():
        return []
    found = set()
    for p in Path(cache).glob("archive-v0/*/**/robot_structural_mcp-*.dist-info"):
        found.add(p.name[len("robot_structural_mcp-"):-len(".dist-info")])
    return sorted(found)


def main():
    print(f"Systeme : {platform.system()} {platform.release()}")
    if not IS_WIN:
        print(f"{KO} Robot Structural Analysis n'existe que sous Windows : connexion impossible sur ce systeme.")
        return

    uvx = find_uvx()
    print(f"{OK if uvx else KO} uvx : {uvx or 'introuvable -> etape 1'}")
    if uvx:
        v = cached_versions(uvx)
        if v:
            print(f"{OK} {PACKAGE} deja telecharge (versions : {', '.join(v)})")
        elif v == []:
            print(f"{KO} {PACKAGE} pas encore telecharge -> etape 2 (prechauffage)")

    insts = installations()
    for i in insts:
        note = "" if i["year"] in TESTED_YEARS else "  (version non testee avec ce serveur)"
        dll = "DLL d'API presente" if i["interop"] else "DLL d'API ABSENTE"
        print(f"{OK if i['interop'] else WARN} Installe : Robot {i['year'] or '?'} (v{i['version'] or '?'}) - {dll}{note}")
        print(f"      {i['exe']}")
    if not insts:
        print(f"{KO} Aucun Robot Structural Analysis trouve dans Program Files\\Autodesk")

    chosen = chosen_installation()
    if chosen:
        print(f"{OK} Windows lance via COM : Robot {chosen['year'] or '?'} -> {chosen['exe']}")
        if not chosen["interop"]:
            print(f"{KO} Pas de Interop.RobotOM.dll a cote de cet executable : reparer l'installation de Robot")
        if len(insts) > 1:
            print(f"{WARN} Plusieurs Robot installes : c'est celui-ci qui sera pilote. "
                  f"Ouvrir CETTE version avant de parler a Claude.")
    else:
        print(f"{KO} 'Robot.Application' n'est pas enregistre : reparer Robot (Panneau de configuration -> Programmes)")

    running = running_robot()
    if running:
        for r in running:
            same = chosen and os.path.normcase(r) == os.path.normcase(chosen["exe"])
            print(f"{OK if same else WARN} Robot en cours : {r}" + ("" if same or not chosen else "  (pas la version pilotee !)"))
    else:
        print(f"{KO} Robot n'est pas ouvert (necessaire seulement pour le test final)")

    cfg = Path.home() / ".claude.json"
    entry = None
    if cfg.exists():
        try:
            entry = json.loads(cfg.read_text(encoding="utf-8")).get("mcpServers", {}).get(NAME)
        except Exception as e:
            print(f"{KO} ~/.claude.json illisible : {e}")
    if entry:
        cmd = entry.get("command", "")
        exists = Path(cmd).exists() or shutil.which(cmd)
        env = entry.get("env", {})
        print(f"{OK} MCP '{NAME}' declare ({cmd})" + ("" if exists else f"  {WARN} commande introuvable"))
        print(f"      args : {' '.join(entry.get('args', []))}")
        ro = env.get("ROBOT_MCP_READ_ONLY", "").lower() in ("1", "true", "yes", "si", "sí")
        print(f"      mode : {'lecture seule' if ro else 'lecture + ecriture (essai a blanc avant chaque ecriture)'}")
        dll = env.get("ROBOT_INTEROP_DLL")
        if dll:
            print(f"      ROBOT_INTEROP_DLL = {dll}" + ("" if Path(dll).exists() else f"  {WARN} fichier absent -> relancer add_mcp.py"))
            if chosen and chosen["interop"] and os.path.normcase(dll) != os.path.normcase(chosen["interop"]):
                print(f"{WARN} La DLL declaree n'est pas celle du Robot lance par COM -> relancer add_mcp.py")
    else:
        print(f"{KO} MCP '{NAME}' non declare dans ~/.claude.json -> etape 3")


if __name__ == "__main__":
    main()
