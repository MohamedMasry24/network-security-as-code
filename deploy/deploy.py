import os
import sys
import yaml
import difflib
from datetime import datetime
from netmiko import ConnectHandler

# the address book and the login
routers = yaml.safe_load(open("deploy/inventory.yaml"))
username = os.environ["NSAC_USER"]
password = os.environ["NSAC_PASSWORD"]


# save a copy of what the device runs now
def backup(name, router):
    config = router.send_command("show running-config")
    time = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"backups/{name}_{time}.cfg"
    open(filename, "w").write(config)
    print("backup saved:", filename)


# show what is different between the device and Git
def show_diff(name, router):
    live = router.send_command("show running-config")
    git = open(f"configs/{name}.cfg").read()
    for line in difflib.unified_diff(live.splitlines(), git.splitlines(), lineterm=""):
        print(line)


# replace the device's config with the one from Git
def deploy(name, router):
    git = open(f"configs/{name}.cfg").read()
    session = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    commands = ["rollback clean-config"] + git.splitlines()

    router.send_config_set(commands, config_mode_command=f"configure session {session}", error_pattern="% Invalid")
    router.send_command(f"configure session {session} commit", read_timeout=60)
    router.send_command("write memory")
    print("deployed:", name)


# visit each device
for name, ip in routers.items():
    try:
        router = ConnectHandler(device_type="arista_eos", host=ip, username=username, password=password)
    except Exception as error:
        print("could not log in to", name, error)
        sys.exit(1)

    router.enable()
    backup(name, router)
    show_diff(name, router)
    if "--dry-run" not in sys.argv:
        deploy(name, router)
        print("still different after the deploy:")
        show_diff(name, router)
    router.disconnect()