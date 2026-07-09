# Monitoring5G

Automatisation de la collecte de données pour des scénarios 5G OAI avec Docker sur Ubuntu.

## Nouvelle architecture

- `main.py` : point d'entrée principal du framework.
- `scenarios/` : scénarios modulaires Python, chacun définissant une fonction `run(context)`.
- `collectors/` : collecteurs de données Docker, Wireshark, logs et trafic.
- `experiments/` : dossiers d'expériences pour organiser les jeux de données et résultats.
- `feature_extraction/` : extraction de features depuis PCAP et logs, puis génération de dataset.
- `core/` : utilitaires existants et compatibilité avec les scénarios YAML hérités.

## Installation Ubuntu

1. Installer Python 3.8+ et Docker sur Ubuntu.
2. Installer Wireshark ou tcpdump pour la capture réseau.
3. Installer les dépendances Python :

```bash
python3 -m pip install -r requirements.txt
```

## Exécution

Lister les scénarios disponibles :

```bash
python3 main.py --list
```

Exécuter un scénario :

```bash
python3 main.py --scenario S01_nominal --compose --stop-after
```

Options utiles :

- `--compose` : démarre Docker Compose avant le scénario.
- `--stop-after` : arrête Docker Compose après l'exécution.
- `--log-dir` : change le répertoire de sortie des logs.
- `--network` : change le réseau Docker à écouter.

## Scénarios fournis

- `S01_nominal`
- `S02_normal`
- `S03_intense`
- `S05_upf_failure`
- `S08_latency`
- `S09_loss`

## Structure des collecteurs

- `collectors/docker.py` : gestion de Docker et `docker compose`.
- `collectors/wireshark.py` : capture PCAP via tshark/tcpdump.
- `collectors/logs.py` : collecte et sauvegarde des logs.
- `collectors/traffic.py` : injection de trafic utilisateur (ping dans container).

## Feature extraction

- `feature_extraction/pcap_features.py`
- `feature_extraction/log_features.py`
- `feature_extraction/build_dataset.py`

> Cette structure est conçue pour être étendue : vous pouvez ajouter des scénarios plus complexes dans `scenarios/` et enrichir l'analyse dans `feature_extraction/`.
