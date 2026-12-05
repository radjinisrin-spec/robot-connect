"""Ajoute le serveur MCP 'robot' (robot-structural-mcp) dans ~/.claude.json (portee utilisateur), sans toucher au reste.

Usage :
  python add_mcp.py            # lecture seule (recommande pour commencer)
  python add_mcp.py --write    # lecture + ecriture (creer noeuds, barres, charges... apres essai a blanc), calcul, enregistrement
  python add_mcp.py --autostart  # autoriser Claude a ouvrir Robot lui-meme s'il est ferme
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from find_uvx import find_uvx
from robot_info import IS_WIN, chosen_installation

NAME = "robot"
PACKAGE_SPEC = "robot-structural-mcp==0.2.1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="Activer les outils d'ecriture, de calcul et d'enregistrement")
    ap.add_argument("--autostart", action="store_true", help="Autoriser l'ouverture automatique de Robot")
    a = ap.parse_args()

    if not IS_WIN:
        sys.exit("Robot Structural Analysis n'existe que sous Windows.")
    uvx = find_uvx()
    if not uvx:
        sys.exit("uvx introuvable : installe uv d'abord (etape 1).")

    chosen = chosen_installation()
    if not chosen:
        sys.exit("'Robot.Application' n'est pas enregistre : Robot est absent ou doit etre repare.")
    if not chosen["interop"]:
        sys.exit(f"Interop.RobotOM.dll introuvable a cote de {chosen['exe']} : reparer l'installation de Robot.")
    print(f"Robot pilote : {chosen['year'] or '?'} (v{chosen['version'] or '?'}) -> {chosen['exe']}")

    # On fixe toujours la DLL : la recherche automatique du serveur ne voit pas le dossier de Robot 2021
    # et prendrait la plus recente si plusieurs versions sont installees.
    env = {"ROBOT_INTEROP_DLL": chosen["interop"]}
    if not a.write:
        env["ROBOT_MCP_READ_ONLY"] = "1"
    if a.autostart:
        env["ROBOT_MCP_AUTOSTART"] = "1"

    entry = {"type": "stdio", "command": uvx, "args": ["--from", PACKAGE_SPEC, "robot-structural-mcp"], "env": env}

    cfg = Path.home() / ".claude.json"
    if cfg.exists():
        backup = cfg.with_name(".claude.json.bak-robot")
        if not backup.exists():
            shutil.copy2(cfg, backup)
            print(f"Sauvegarde : {backup}")
        data = json.loads(cfg.read_text(encoding="utf-8"))
    else:
        data = {}

    servers = data.setdefault("mcpServers", {})
    if servers.get(NAME) == entry:
        print(f"'{NAME}' est deja configure exactement comme ca. Rien a changer.")
        return
    servers[NAME] = entry
    tmp = cfg.with_name(".claude.json.tmp-robot")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(cfg)
    print(f"'{NAME}' ajoute dans {cfg} ({'lecture + ecriture' if a.write else 'lecture seule'})")
    print(f"  commande : {uvx} --from {PACKAGE_SPEC} robot-structural-mcp")
    print("Redemarre Claude Code (nouvelle conversation) pour charger le serveur.")


if __name__ == "__main__":
    main()
