import os


def _env_to_int(env_var_name: str, port_default: int) -> int:
    """
    Converts an environment variable to an integer if it exists (is not None) or is not "".
    Else, returns the default port number.
    """
    input_port = os.getenv(env_var_name)
    if input_port is None or input_port.strip() == "":
        return port_default
    return int(input_port)


DEVICES_CONFIG = {
    "dut_r_json": {
        "vendor": "vendor1",
        "type": "restconf",
        "format": "json",
        "name": "Smart-Office-RESTCONF-JSON",
        "ip": os.getenv("DUT_IP", "127.0.0.1"),
        "port": _env_to_int("DUT_RESTCONF_PORT", 8080),
        "user": os.getenv("DUT_USER", "admin"),
        "password": os.getenv("DUT_PASSWORD", "admin")
    },
    "dut_r_xml": {
        "vendor": "vendor1",
        "type": "restconf",
        "format": "xml",
        "name": "Smart-Office-RESTCONF-XML",
        "ip": os.getenv("DUT_IP", "127.0.0.1"),
        "port": _env_to_int("DUT_RESTCONF_PORT", 8080),
        "user": os.getenv("DUT_USER", "admin"),
        "password": os.getenv("DUT_PASSWORD", "admin")
    },
    "dut_n": {
        "vendor": "vendor1",
        "type": "netconf",
        "name": "Smart-Office-NETCONF",
        "ip": os.getenv("DUT_IP", "127.0.0.1"),
        "port": _env_to_int("DUT_NETCONF_PORT", 830),
        "user": os.getenv("DUT_USER", "admin"),
        "password": os.getenv("DUT_PASSWORD", "admin")
    }
}
