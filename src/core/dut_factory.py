import json
import logging

from src.core.base_dut import BaseDUT
from src.devices_dut import DEVICES_CONFIG
from src.vendors.vendor1.netconf_dut import NetconfDUT_vendor1
from src.vendors.vendor1.restconf_dut import RestconfDUT_vendor1

logger = logging.getLogger(__name__)

_DUT_REGISTRY: dict[tuple[str, str], type[BaseDUT]] = {
    ('vendor1', 'netconf'): NetconfDUT_vendor1,
    ('vendor1', 'restconf'): RestconfDUT_vendor1,
}


def _sanitize_config(cfg_data: dict) -> dict:
    """Sanitize configuration data by removing sensitive information."""
    safe_cfg_data = {k: ('***REDACTED***' if k.lower() in ['password', 'passwd'] else v) for k, v in cfg_data.items()}
    return safe_cfg_data


def create_dut(device_key: str) -> BaseDUT:
    """Factory function to instantiate the correct DUT based on vendor, protocol and config."""
    if device_key not in DEVICES_CONFIG:
        available = ', '.join(DEVICES_CONFIG.keys())
        raise KeyError(f"Unknown device_key '{device_key}'. Available keys: {available}")

    cfg = DEVICES_CONFIG[device_key]
    vendor = cfg.get('vendor', 'vendor1').lower()
    protocol = cfg['type'].lower()

    logger.info(f"Instantiating DUT '{device_key}' (vendor={vendor}, protocol={protocol})")
    if logger.isEnabledFor(logging.DEBUG):
        safe_cfg = _sanitize_config(cfg)
        logger.debug(json.dumps(safe_cfg, indent=4, ensure_ascii=False))

    dut_cls = _DUT_REGISTRY.get((vendor, protocol))
    if not dut_cls:
        list_of_combinations = sorted(_DUT_REGISTRY.keys())
        raise ValueError(f"Unsupported DUT combination: vendor='{vendor}', protocol='{protocol}'.\n"
            f"List of available combinations: {list_of_combinations}")

    if protocol == 'restconf':
        return dut_cls(
            name=cfg['name'],
            ip=cfg['ip'],
            restconf_port=cfg['port'],
            user=cfg['user'],
            password=cfg['password'],
            payload_format=cfg.get('format', 'json'),
        )

    return dut_cls(
        name=cfg['name'],
        ip=cfg['ip'],
        netconf_port=cfg['port'],
        user=cfg['user'],
        password=cfg['password'],
    )
