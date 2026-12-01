import ipaddress

protocols = ("TCP", "UDP")
activity_logs = []
# Rules can include source_cidr or destination_cidr, such as "192.0.2.0/24".
firewall_rules = [
    {"port": 443, "protocol": "TCP", "action": "ALLOW"},
    {"port": 80, "protocol": "TCP", "action": "ALLOW"},
    {"port": 23, "protocol": "TCP", "action": "DENY"},
    {"port": 53, "protocol": "UDP", "action": "ALLOW"},
]


def main():
    while True:
        print("====================================================")
        print("    Welcome to the Firewall Simulation Program!")
        print("====================================================")
        print("1. Simulate network traffic")
        print("2. Display firewall rules")
        print("3. View activity logs")
        print("4. Display summary")
        print("5. Exit")
        user_input = input("Please select an option (1-5): ").strip()
        if user_input == "1":
            traffic = get_traffic()
            display_traffic(traffic)
            decision = evaluate_traffic(traffic)
            print(f"Firewall Decision: {decision}")
            log_traffic(traffic, decision)
        elif user_input == "2":
            display_firewall_rules()
        elif user_input == "3":
            display_activity_logs()
        elif user_input == "4":
            display_summary()
        elif user_input == "5":
            print("Exiting the program.")
            break
        else:
            print("Invalid option. Please select an option between 1 and 5.")


def display_firewall_rules():
    print("====================================================")
    print("               Firewall Rules")
    print("====================================================")
    for rule in firewall_rules:
        source = rule.get("source_cidr", "Any")
        destination = rule.get("destination_cidr", "Any")
        print(f"Port: {rule['port']}, Protocol: {rule['protocol']}, "
              f"Source: {source}, Destination: {destination}, Action: {rule['action']}")

def evaluate_traffic(traffic):
    for rule in firewall_rules:
        if (rule["port"] != traffic["destination_port"] or
                rule["protocol"] != traffic["protocol"]):
            continue
        if ("source_cidr" in rule and
                ipaddress.IPv4Address(traffic["source_ip"]) not in
                ipaddress.IPv4Network(rule["source_cidr"])):
            continue
        if ("destination_cidr" in rule and
                ipaddress.IPv4Address(traffic["destination_ip"]) not in
                ipaddress.IPv4Network(rule["destination_cidr"])):
            continue
        return rule["action"]
    return "DENY"


def log_traffic(traffic, decision):
    log_entry = {
        "source_ip": traffic['source_ip'],
        "destination_ip": traffic['destination_ip'],
        "destination_port": traffic['destination_port'],
        "protocol": traffic['protocol'],
        "decision": decision
    }
    activity_logs.append(log_entry)


def display_activity_logs():
    print("====================================================")
    print("               Activity Logs")
    print("====================================================")
    if not activity_logs:
        print("No activity logs available.")
    else:
        for log in activity_logs:
            print(f"Source IP: {log['source_ip']}, Destination IP: {log['destination_ip']}, "
                  f"Destination Port: {log['destination_port']}, Protocol: {log['protocol']}, "
                  f"Decision: {log['decision']}")


def display_summary():
    allowed_count = sum(1 for log in activity_logs if log['decision'] == "ALLOW")
    denied_count = sum(1 for log in activity_logs if log['decision'] == "DENY")
    print("====================================================")
    print("               Firewall Summary")
    print("====================================================")
    print(f"Total Traffic Records: {len(activity_logs)}")
    print(f"Allowed Traffic: {allowed_count}")
    print(f"Denied Traffic: {denied_count}")


def get_ip(prompt):
    while True:
        ip = input(prompt).strip()
        try:
            ipaddress.IPv4Address(ip)
            return ip
        except ValueError:
            print("Invalid IP address. Please enter a valid IPv4 address.")


def get_port(prompt):
    while True:
        try:
            port = int(input(prompt))
            if port < 1 or port > 65535:
                print("Invalid port number. Please enter a port number between 1 and 65535.")
                continue

            return port
        except ValueError:
            print("Invalid port number. Please enter a valid integer.")


def get_protocol(prompt):
    while True:
        protocol = input(prompt).strip().upper()
        if protocol not in protocols:
            print("Invalid protocol. Please enter either TCP or UDP.")
        else:
            return protocol


def get_traffic():
    source_ip = get_ip("Enter the source IP address: ")
    destination_ip = get_ip("Enter the destination IP address: ")
    destination_port = get_port("Enter the destination port: ")
    protocol = get_protocol("Enter the protocol (TCP/UDP): ")

    traffic = {
        "source_ip": source_ip,
        "destination_ip": destination_ip,
        "destination_port": destination_port,
        "protocol": protocol
    }

    return traffic


def display_traffic(traffic):
    print("====================================================")
    print("               Traffic information")
    print("====================================================")

    print(f"Source IP: {traffic['source_ip']}")
    print(f"Destination IP: {traffic['destination_ip']}")
    print(f"Destination Port: {traffic['destination_port']}")
    print(f"Protocol: {traffic['protocol']}")


if __name__ == "__main__":
    main()
