name = "S09_loss"
description = "Scénario perte : évaluer la perte de paquets et collecter les logs associés"


def run(context):
    context.capture("S09_loss.pcap", duration=20)
    return True, "Capture de perte réalisée"
