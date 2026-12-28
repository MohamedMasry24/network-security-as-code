
import os                             # reads values from the terminal
import sys                            # lets the script stop with a code
import yaml                           # reads YAML files
import difflib                        # compares two texts
from netmiko import ConnectHandler    # logs in to devices
import subprocess                     # runs another program

devices = yaml.safe_load(open("deploy/inventory.yaml"))   # we put the devices in the configs 
username = os.environ["NSAC_USER"]
password = os.environ["NSAC_PASSWORD"]
# cEOS can't load this line on Vlan10 and Vlan20, so core1 always shows it twice
acl = "+   ip access-group GUESTS_TO_SERVERS in"
known = {"core1": [acl, acl], "edge1": []}


drift = False


for name, ip in devices.items():    # go through the devices in the inventory 
   
    device = ConnectHandler(device_type="arista_eos", host=ip, username=username, password=password)   # we log into the device
    device.enable()    #switches the device to admin mode
    live = device.send_command("show running-config")   # check its current running config 
    git = open(f"configs/{name}.cfg").read()     # we get the configurations stored in git  
    device.disconnect()   # close it 
    changes = list(difflib.unified_diff(live.splitlines(), git.splitlines(), lineterm=""))   # compare them line by line and keep the differences in a list
    
       # keep only the real differences: the lines that start with + or -

    real = []                          # an empty list to store
    for line in changes[2:]:           # look at each line, one at a time , 2 so that we ignore the first 2 lines

        if line.startswith("+"):       # Git has this line, the device doesn't
            real.append(line)          # put it in the basket

        elif line.startswith("-"):     # the device has this line, Git doesn't
            real.append(line)          # put it in the basket

    if real != known[name]:            # not what I expect for this device?
        print(name, "they are not the same.")
        drift = True
        for line in real:              # show only the real differences
            print(line)
    else:
        print(name, "they are the same.")   

    # test 7.4 
        
if drift and "--fix" in sys.argv:                             # "is --fix in the words I typed?"
    subprocess.run([sys.executable, "deploy/deploy.py"])      # run this file

if drift:
    sys.exit(1)    # if false then exit 