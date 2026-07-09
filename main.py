import argparse
import importlib
import sys
from pathlib import Path
from typing import List

import config
from collectors.docker import compose_down, compose_up
from collectors.logs import collect_container_logs, save_text
from collectors.traffic import ping_in_container
from collectors.wireshark import capture_pcap
from scenarios import list_scenarios, load_scenario


class ScenarioContext:
    def __init__(
        self,
        log_dir: Path,
        network_name: str,
        ue_ip: str,
        compose_dir: str,
        compose_files: List[str],
        ping_container: str,
        capture_filter: str,
    ):
        self.log_dir = log_dir
        self.network_name = network_name
        self.ue_ip = ue_ip
        self.compose_dir = compose_dir
        self.compose_files = compose_files
        self.ping_container = ping_container
        self.capture_filter = capture_filter
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def start_compose(self):
        print(f"[DOCKER] Lancement du compose depuis {self.compose_dir}")
        compose_up(self.compose_dir, self.compose_files)

    def stop_compose(self):
        print(f"[DOCKER] Arrêt du compose depuis {self.compose_dir}")
        compose_down(self.compose_dir, self.compose_files)

    def capture(self, output_name: str, duration: int = 15):
        output_path = self.log_dir / output_name
        print(f"[CAPTURE] Capture vers {output_path}")
        capture_pcap(str(output_path), self.network_name, self.capture_filter, duration)
        return str(output_path)

    def ping(self, target_ip: str = None, count: int = 4):
        target_ip = target_ip or self.ue_ip
        print(f"[PING] Exécution ping depuis {self.ping_container} vers {target_ip}")
        result = ping_in_container(self.ping_container, target_ip, count=count)
        return result

    def collect_logs(self, container_name: str, output_name: str):
        output_path = self.log_dir / output_name
        print(f"[LOGS] Collecte des logs de {container_name}")
        collect_container_logs(container_name, str(output_path))
        return str(output_path)

    def save_text(self, output_name: str, content: str):
        output_path = self.log_dir / output_name
        print(f"[SAVE] Écriture de {output_path}")
        save_text(str(output_path), content)
        return str(output_path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Déploiement 5G OAI sur Ubuntu avec scénarios modulaires")
    parser.add_argument("--list", action="store_true", help="Lister les scénarios disponibles")
    parser.add_argument("--scenario", help="Identifiant du scénario à exécuter")
    parser.add_argument("--compose", action="store_true", help="Démarrer Docker Compose avant le scénario")
    parser.add_argument("--stop-after", action="store_true", help="Arrêter Docker Compose après l'exécution")
    parser.add_argument("--log-dir", default=config.LOG_DIR, help="Répertoire de sortie des logs")
    parser.add_argument("--compose-dir", default=config.DEFAULT_COMPOSE_DIR, help="Répertoire du docker-compose")
    parser.add_argument("--network", default=config.DEFAULT_NETWORK, help="Nom du réseau Docker à écouter")
    parser.add_argument("--ue-ip", default=config.DEFAULT_UE_IP, help="Adresse IP de l'UE cible")
    parser.add_argument("--ping-container", default="oai-ext-dn", help="Container utilisé pour le ping")
    parser.add_argument("--capture-filter", default=config.DEFAULT_CAPTURE_FILTER, help="Filtre de capture pour Wireshark / tcpdump")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.list:
        print("Scénarios disponibles :")
        for scenario in list_scenarios():
            print(f" - {scenario}")
        return 0

    if not args.scenario:
        print("Erreur : veuillez préciser --scenario ou --list")
        return 1

    available = list_scenarios()
    if args.scenario not in available:
        print(f"Scénario introuvable : {args.scenario}")
        print("Utilisez --list pour afficher les scénarios disponibles.")
        return 2

    context = ScenarioContext(
        log_dir=Path(args.log_dir),
        network_name=args.network,
        ue_ip=args.ue_ip,
        compose_dir=args.compose_dir,
        compose_files=["docker-compose.yml"],
        ping_container=args.ping_container,
        capture_filter=args.capture_filter,
    )

    if args.compose:
        context.start_compose()

    scenario_module = load_scenario(args.scenario)
    print(f"\n=== Exécution du scénario {args.scenario} ===")
    result = scenario_module.run(context)
    if isinstance(result, tuple) and len(result) == 2:
        success, message = result
    else:
        success = bool(result)
        message = "Succès" if success else "Échec"

    print(f"\nRésultat : {'✅' if success else '❌'} {message}")

    if args.stop_after and args.compose:
        context.stop_compose()

    return 0 if success else 3


if __name__ == "__main__":
    sys.exit(main())
