name = "S05_upf_failure"
description = "Scénario UPF failure : collecter les logs de l'UPF et simuler une panne"


def run(context):
    context.collect_logs("oai-upf", "S05_upf_failure_upf.log")
    return True, "Logs UPF collectés pour analyse"
