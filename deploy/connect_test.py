from getpass import getpass  # its job is to hide the password for important stuff while typing
from netmiko import ConnectHandler   #tides up the code 


router = { 
"device_type": "arista_eos" , 
"host": "172.20.20.4",
"username": "admin",
"password": getpass("Router password: "),
}

connection = ConnectHandler(**router)             # log in
print(connection.send_command("show version"))    # run this command when you log in , print the answer
connection.disconnect()  #logs out