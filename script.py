import argparse
import os

from core.controller import ScenarioController


def is_root():
    if os.name == "nt":
        return True
    try:
        return os.geteuid() == 0
    except AttributeError:
        return False


def parse_args():
    parser = argparse.ArgumentParser(description="Automatisation de collecte 5G OAI via Docker et capture réseau.")
    parser.add_argument("--config", default="scenarios.yaml", help="Fichier YAML de définition des scénarios")
    parser.add_argument("--scenario", help="ID du scénario à exécuter")
    parser.add_argument("--skip-compose", action="store_true", help="Ne pas lancer docker compose automatiquement")
    parser.add_argument("--stop-after", action="store_true", help="Arrêter docker compose à la fin")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if not is_root():
        print("⚠️ Avertissement : vous n'êtes pas root. Certaines commandes Docker/Tshark peuvent échouer.")

    controller = ScenarioController(
        scenario_file=args.config,
        selected_scenario=args.scenario,
        skip_compose=args.skip_compose,
        stop_after=args.stop_after,
    )
    controller.run()
