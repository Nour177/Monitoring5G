import os
import shlex
import shutil
import subprocess
import threading
import time
from pathlib import Path

import yaml

import config
from core.docker_utils import compose_down, compose_up, exec_in_container, get_container_logs
from core.network_monitor import capture_traffic


class ScenarioController:
    def __init__(self, scenario_file=None, selected_scenario=None, skip_compose=False, stop_after=False):
        self.scenario_file = scenario_file or config.SCENARIO_FILE
        self.selected_scenario = selected_scenario
        self.skip_compose = skip_compose
        self.stop_after = stop_after
        self.definition = self.load_scenario_definition(self.scenario_file)
        self.defaults = self.definition.get("default", {})
        self.scenarios = self.definition.get("scenarios", [])
        self.log_dir = os.path.expanduser(self.defaults.get("log_dir", config.LOG_DIR))
        self.data_dir = os.path.expanduser(self.defaults.get("data_dir", config.DATA_DIR))
        os.makedirs(self.log_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)

    def load_scenario_definition(self, file_path):
        with open(file_path, "r", encoding="utf-8") as stream:
            return yaml.safe_load(stream) or {}

    def run(self):
        print("⚡ DÉMARRAGE DU CONTROLLER 5G OAI ⚡")

        if not self.skip_compose:
            self.start_docker_compose()

        for scenario in self.filtered_scenarios():
            success, message = self.execute_scenario(scenario)
            print(f"\n📄 Scénario '{scenario['id']}' - {scenario.get('name', 'Sans nom')} : {message}")
            if not success:
                print("⚠️  Scénario terminé avec des anomalies.")

        if self.stop_after and not self.skip_compose:
            self.stop_docker_compose()

        print(f"\n✅ Exécution terminée. Logs disponibles dans : {self.log_dir}")

    def filtered_scenarios(self):
        if self.selected_scenario:
            return [s for s in self.scenarios if s.get("id") == self.selected_scenario]
        return self.scenarios

    def start_docker_compose(self):
        compose_dir = os.path.expanduser(self.defaults.get("docker_compose_dir", config.DEFAULT_COMPOSE_DIR))
        compose_files = self.defaults.get("compose_files", ["docker-compose.yml"])
        print(f"[DOCKER] Lancement de docker compose dans {compose_dir}...")
        compose_up(compose_dir, compose_files)

    def stop_docker_compose(self):
        compose_dir = os.path.expanduser(self.defaults.get("docker_compose_dir", config.DEFAULT_COMPOSE_DIR))
        compose_files = self.defaults.get("compose_files", ["docker-compose.yml"])
        print(f"[DOCKER] Arrêt de docker compose dans {compose_dir}...")
        compose_down(compose_dir, compose_files)

    def execute_scenario(self, scenario):
        actions = scenario.get("actions", [])
        self.current_scenario = scenario

        if not actions:
            return False, "Aucune action définie pour ce scénario."

        for action in actions:
            try:
                self.execute_action(action)
            except Exception as exc:
                return False, f"Erreur action '{action.get('type')}': {exc}"

        return True, "Scénario exécuté avec succès."

    def execute_action(self, action):
        action_type = action.get("type")

        if action_type == "capture":
            self.action_capture(action)
        elif action_type == "docker_exec":
            self.action_docker_exec(action)
        elif action_type == "logs":
            self.action_logs(action)
        elif action_type == "assert_log_contains":
            self.action_assert_log_contains(action)
        elif action_type == "sleep":
            self.action_sleep(action)
        else:
            raise ValueError(f"Type d'action non pris en charge : {action_type}")

    def action_capture(self, action):
        output = os.path.join(self.log_dir, action.get("output", "capture.pcap"))
        duration = int(action.get("duration", self.defaults.get("capture_duration", 15)))
        network = action.get("network", self.defaults.get("network", config.DEFAULT_NETWORK))
        capture_filter = action.get("filter", self.defaults.get("capture_filter", config.DEFAULT_CAPTURE_FILTER))

        print(f"[CAPTURE] Capture réseau sur {network} pendant {duration}s -> {output}")
        capture_traffic(output, network, capture_filter, duration)

    def action_docker_exec(self, action):
        container = action.get("container")
        command = action.get("command")
        output_path = os.path.join(self.log_dir, action.get("output", "docker_exec.log"))
        assert container, "Le container doit être renseigné pour docker_exec"
        assert command, "La commande doit être renseignée pour docker_exec"

        shell_command = f"sh -c {shlex.quote(command)}"
        print(f"[DOCKER] Exécution dans {container} : {command}")
        result = exec_in_container(container, shell_command)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result)

        expected = action.get("assert_contains")
        if expected and expected not in result:
            raise RuntimeError(f"Le résultat ne contient pas '{expected}'")

    def action_logs(self, action):
        container = action.get("container")
        output_path = os.path.join(self.log_dir, action.get("output", f"{container}_log.log"))
        assert container, "Le container doit être renseigné pour logs"

        print(f"[DOCKER] Collecte des logs du container {container}")
        logs = get_container_logs(container)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(logs)

    def action_assert_log_contains(self, action):
        container = action.get("container")
        keywords = action.get("contains", [])
        assert container, "Le container doit être renseigné pour assert_log_contains"
        assert isinstance(keywords, list) and keywords, "La liste contains doit être renseignée"

        print(f"[ASSERT] Vérification des logs {container} pour {keywords}")
        logs = get_container_logs(container)
        missing = [word for word in keywords if word not in logs]
        if missing:
            raise RuntimeError(f"Mots clés manquants dans les logs de {container} : {missing}")

    def action_sleep(self, action):
        duration = int(action.get("duration", 1))
        print(f"[WAIT] Pause de {duration}s")
        time.sleep(duration)
