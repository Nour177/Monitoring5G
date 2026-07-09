name = "S03_intense"
description = "Scénario intense : trafic RAN élevé et capture de latence"


def run(context):
    context.capture("S03_intense.pcap", duration=30)
    return True, "Scénario intense simulé"
