import ipaddress

device_types = ("PC", "Server", "Router", "Switch")
statuses = ("Online", "Offline")
inventory = []

program_running = True
while program_running:

    print("================================NETWORK DEVICE INVENTORY================================")
    print("1. Add a new device")
    print("2. View all devices")
    print("3. Search for a device")
    print("4. Update device status")
    print("5. Remove a device")
    print("6. View inventory summary")
    print("7. Exit")

    try:
        user_option = int(input("Please select an option (1-7): "))
    except ValueError:
        print("Invalid input. Please enter a number (1-7).")
        continue

    if user_option < 1 or user_option > 7:
        print("Invalid option. Please select a valid option (1-7).")
        continue
    

    if user_option == 7:
        program_running = False
        print("Exiting the program. Goodbye!")
        break
    
    if user_option == 1:
        hostname = input("Enter the hostname: ").strip().upper()
        if hostname in [device['hostname'] for device in inventory]:
            print("Device with this hostname already exists in the inventory.")
        elif hostname == "":
            print("Hostname cannot be empty. Please enter a valid hostname.")
        else:
            ip_address =(input("Enter the IP address: ")).strip()
            if ip_address == "":
                print("IP address cannot be empty. Please enter a valid IP address.")
                continue
            try:
                ipaddress.IPv4Address(ip_address)
            except ValueError:
                print("Invalid IP address. Please enter a valid IPv4 address.")
                continue

            device_type = input(f"Enter the device type {device_types}: ").strip().upper()
            if device_type not in device_types:
                print("Invalid device type. Please select from the available options.")
                continue

            status = input(f"Enter the status {statuses}: ").strip().capitalize()
            if status not in statuses:
                print("Invalid status. Please select from the available options.")
                continue

            new_device = {
                "hostname": hostname,
                "ip_address": ip_address,
                "device_type": device_type,
                "status": status
            }
            inventory.append(new_device)
            print("Device added successfully!")
    elif user_option == 2:
        if not inventory:
            print("Inventory is empty.")
        else:
            print("All devices in inventory:")
            for device in inventory:
                print(f"Hostname: {device['hostname']}, IP Address: {device['ip_address']}, Device Type: {device['device_type']}, Status: {device['status']}")
    elif user_option == 3:
        if not inventory:
            print("Inventory is empty.")
        else:
            search_hostname = input("Enter the hostname to search for: ")
            search_hostname = search_hostname.strip().upper()   
            found_device = None
            for device in inventory:
                if device['hostname'] == search_hostname:
                    found_device = device
                    break
            if found_device:
                print(f"Device found: Hostname: {found_device['hostname']}, IP Address: {found_device['ip_address']}, Device Type: {found_device['device_type']}, Status: {found_device['status']}")
            else:
                print("Device not found.")
    elif user_option == 4:
        if not inventory:
            print("Inventory is empty.")
        else:
            update_hostname = input("Enter the hostname of the device to update: ")
            update_hostname = update_hostname.strip().upper()
            found_device = None
            for device in inventory:
                if device['hostname'] == update_hostname:
                    found_device = device
                    break
            if found_device:
                new_status = input(f"Enter the new status {statuses}: ")
                new_status = new_status.strip().capitalize()
                if new_status in statuses:
                    found_device['status'] = new_status
                    print("Device status updated successfully!")
                else:
                    print("Invalid status. Please select from the available options.")
            else:
                print("Device not found.")
    elif user_option == 5:
        if not inventory:
            print("Inventory is empty.")
        else:
            remove_hostname = input("Enter the hostname of the device to remove: ")
            remove_hostname = remove_hostname.strip().upper()
            found_device = None
            for device in inventory:
                if device['hostname'] == remove_hostname:
                    found_device = device
                    break
            if found_device:
                inventory.remove(found_device)
                print("Device removed successfully!")
            else:
                print("Device not found.")
    elif user_option == 6:
        if not inventory:
            print("Inventory is empty.")
        else:
            total_devices = len(inventory)
            online_devices = sum(1 for device in inventory if device['status'] == "Online")
            offline_devices = total_devices - online_devices
            print(f"Total devices: {total_devices}")
            print(f"Online devices: {online_devices}")
            print(f"Offline devices: {offline_devices}")
