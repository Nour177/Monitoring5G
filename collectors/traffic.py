from collectors.docker import exec_in_container


def ping_in_container(container_name, target_ip, count=4):
    command = f"ping -c {count} {target_ip}"
    return exec_in_container(container_name, command)
