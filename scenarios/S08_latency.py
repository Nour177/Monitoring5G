name = "S08_latency"
description = "Scénario latence : capture de trafic et mesure de latence exploitée"


def run(context):
    context.capture("S08_latency.pcap", duration=20)
    return True, "Capture latence réalisée"
