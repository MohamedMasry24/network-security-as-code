import os
import yaml
from netmiko import ConnectHandler

# the address book and the login
routers = yaml.safe_load(open("deploy/inventory.yaml"))
username = os.environ["NSAC_USER"]
password = os.environ["NSAC_PASSWORD"]

# visit each router
for name, ip in routers.items():
    router = ConnectHandler(device_type = "arista_eos" , host = ip , username = username , password = password)
    print(name,router.send_command("show hostname"))
    router.disconnect()