name = "S02_normal"
description = "Scénario normal : capture basique et logs du coeur réseau"


def run(context):
    context.capture("S02_normal.pcap", duration=20)
    context.collect_logs("oai-amf", "S02_normal_amf.log")
    return True, "Scénario normal exécuté avec succès"
