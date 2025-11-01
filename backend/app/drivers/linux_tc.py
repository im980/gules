import subprocess
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Configuration ---
# The network interface to apply rules on. This should be configurable.
NETWORK_INTERFACE = "eth0"


def _run_command(command):
    """Helper function to run a shell command and log its output."""
    try:
        logger.info(f"Running command: {' '.join(command)}")
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        logger.info(f"Command output: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Command failed: {e.stderr}")
        return False
    except FileNotFoundError:
        logger.error(f"Command not found: {command[0]}. Is 'tc' or 'iptables' installed and in the PATH?")
        return False

# --- Traffic Shaping (tc) ---

def apply_speed_limit(ip_address: str, download_kbps: int, upload_kbps: int):
    """
    Applies download and upload speed limits to a specific IP address using tc.
    This is a simplified example. A more robust implementation would use HTB (Hierarchical Token Bucket).
    """
    # Simple TBF (Token Bucket Filter) example.
    # It's less accurate for complex scenarios but easier to demonstrate.

    # Download limit (ingress traffic)
    # To control ingress, we need an Intermediate Functional Block (IFB) device.
    # This setup is complex. For this example, we'll focus on the simpler egress limit.
    logger.warning("Download limit (ingress) is complex and not implemented in this basic driver.")

    # Upload limit (egress traffic)
    # 1. Delete existing qdisc for the interface (if any)
    _run_command(["tc", "qdisc", "del", "dev", NETWORK_INTERFACE, "root"])

    # 2. Add a root HTB qdisc
    _run_command(["tc", "qdisc", "add", "dev", NETWORK_INTERFACE, "root", "handle", "1:", "htb", "default", "10"])

    # 3. Add a class for the limited traffic
    _run_command([
        "tc", "class", "add", "dev", NETWORK_INTERFACE, "parent", "1:", "classid", "1:1",
        "htb", "rate", f"{upload_kbps}kbit"
    ])

    # 4. Create a filter to direct traffic from the IP to this class
    _run_command([
        "tc", "filter", "add", "dev", NETWORK_INTERFACE, "protocol", "ip", "parent", "1:0",
        "prio", "1", "u32", "match", "ip", "src", ip_address, "flowid", "1:1"
    ])

def remove_speed_limit(ip_address: str):
    """Removes all tc rules. A more specific removal would be needed in a multi-user setup."""
    logger.info(f"Removing all tc qdiscs from interface {NETWORK_INTERFACE}.")
    _run_command(["tc", "qdisc", "del", "dev", NETWORK_INTERFACE, "root"])


# --- Blocking (iptables) ---

def block_device(ip_address: str):
    """
    Blocks a device from accessing the internet using iptables.
    It blocks forwarding, which is typical for a gateway setup.
    """
    # Check if a rule already exists to avoid duplicates
    # Using the '-C' or '--check' option
    check_command = ["iptables", "-C", "FORWARD", "-s", ip_address, "-j", "DROP"]
    if subprocess.run(check_command, capture_output=True).returncode != 0:
        # Rule does not exist, so add it
        return _run_command(["iptables", "-I", "FORWARD", "1", "-s", ip_address, "-j", "DROP"])
    else:
        logger.info(f"iptables block rule for {ip_address} already exists.")
        return True


def unblock_device(ip_address: str):
    """Unblocks a device by deleting the corresponding iptables rule."""
     # Check if a rule exists before trying to delete it
    check_command = ["iptables", "-C", "FORWARD", "-s", ip_address, "-j", "DROP"]
    if subprocess.run(check_command, capture_output=True).returncode == 0:
        # Rule exists, so delete it
        return _run_command(["iptables", "-D", "FORWARD", "-s", ip_address, "-j", "DROP"])
    else:
        logger.info(f"iptables block rule for {ip_address} does not exist.")
        return True
