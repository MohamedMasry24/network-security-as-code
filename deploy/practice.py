# ---------- STEP 1: the tools ----------
import sys  
import os  # get stuff from the terminal 
import yaml
from datetime import datetime
from Netmiko import Connecthandler
import difflib

devices = yaml.safe_load(open("deploy/inventory.yaml"))  # we call the devices from the file 
username = os.environ["NSAC_USER"]  # we get the username from terminal
password = os.environ["NSAC_PASSWORD"] # we get the password from terminal 
now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") # we make a timestamp 


# ---------- STEP 2: visit each device ----------
# for each name and ip in devices:
for name, ip in devices.items():
    device = ConnectHandler(device_type="arista_eos", host=ip, username=username, password=password)
    device.enable()
    print(name, device.send_command("show hostname"))
    device.disconnect()

    # log in to the device (type, address, username, password)
    # switch to enable mode


    # ---------- STEP 3: backup ----------
    # ask the device for its running config, call it "live"
    # write "live" into a file in backups/, with the name and the timestamp
    # print that the backup is saved


    # ---------- STEP 4: show the difference ----------
    # read this device's file from configs/, call it "git"
    # for each line in the comparison of live and git:
        # print the line


    # ---------- STEP 5: deploy ----------
    # if "--dry-run" is not in the words I typed:
        # make the command list: "rollback clean-config", then all the lines of git
        # send the list inside a session named after the timestamp
        # commit that session
        # save the config on the device
        # print that it's deployed


    # log out