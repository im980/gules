from scapy.all import arp_request, srp, Ether
from .. import schemas

def get_network_devices(network: str = "192.168.1.0/24"):
    """
    Scans the given network for devices using ARP requests.
    This function requires root privileges to run.

    :param network: The network to scan in CIDR notation (e.g., "192.168.1.0/24").
    :return: A list of Device schemas.
    """
    # Create an ARP request packet
    arp_req = arp_request()
    arp_req.pdst = network

    # Create an Ethernet frame to wrap the ARP request
    ether_frame = Ether(dst="ff:ff:ff:ff:ff:ff")

    # Combine the Ethernet frame and the ARP request
    packet = ether_frame / arp_req

    # Send the packet and receive responses
    # srp() sends packets and receives answers. It returns two lists:
    # answered_list contains pairs of (sent_packet, received_response)
    # unanswered_list contains packets that were sent but received no response.
    # The timeout parameter is set to 2 seconds to avoid waiting too long.
    # The verbose parameter is set to False to suppress detailed output.
    answered_list, _ = srp(packet, timeout=2, verbose=False)

    devices = []
    for sent, received in answered_list:
        # The source MAC address is in the Ethernet layer (received.src)
        # The source IP address is in the ARP layer (received.psrc)
        device = schemas.Device(
            mac_address=received.src,
            ip_address=received.psrc,
            # Hostname discovery would require another step (e.g., DNS PTR lookup)
            hostname=f"Host-{received.psrc}",
        )
        devices.append(device)

    return devices

# Example usage (for testing):
if __name__ == "__main__":
    # This part will only run when the script is executed directly
    print("Scanning for devices...")
    # You might need to change the network address based on your local network setup.
    found_devices = get_network_devices("192.168.1.0/24")
    print(f"Found {len(found_devices)} devices:")
    for dev in found_devices:
        print(f"  IP: {dev.ip_address}\tMAC: {dev.mac_address}")
