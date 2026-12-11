import logging
import os
from datetime import datetime

import pytest

from src.core.dut_factory import create_dut

logger = logging.getLogger(__name__)

DUT_CONFIGS = {"netconf": "dut_n", "restconf_json": "dut_r_json", "restconf_xml": "dut_r_xml"}


def pytest_addoption(parser):
    """Adds CLI option to run tests against a single DUT target or all."""
    valid_choices = ["all", *DUT_CONFIGS.keys()]
    env_default = os.getenv("DUT_TARGET", "all").strip().lower()
    parser.addoption("--dut-target", action="store", default=env_default, choices=valid_choices,
                      help="Select DUT target: all, netconf, restconf_json, or restconf_xml (or set DUT_TARGET env)")


def pytest_generate_tests(metafunc):
    """Parametrizes the 'dut' fixture based on --dut-target."""
    if "dut" not in metafunc.fixturenames:
        return

    selected = metafunc.config.getoption("--dut-target")
    if selected == "all":
        keys = list(DUT_CONFIGS.keys())
    else:
        keys = [selected]

    params = [DUT_CONFIGS[k] for k in keys]
    metafunc.parametrize("dut", params, ids=keys, scope="module", indirect=True)


def pytest_configure(config):
    """Creates the reports directory and sets a timestamped HTML report path."""
    os.makedirs("reports", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    config.option.htmlpath = f"reports/tests_report_{timestamp}.html"


@pytest.fixture(scope="module")
def dut(request):
    """Creates, connects, and cleans up a DUT instance for the selected protocol/format."""
    device = create_dut(request.param)
    device.connect()

    yield device

    for action_name, action in (('delete test door', lambda: device.security_door_delete('DOOR-04')),
                                ('restore system-enabled', lambda: device.system_enabled_configure(True)),
                                ('disconnect', device.disconnect)):
        try:
            action()
        except Exception as exc:
            logger.warning(f"Teardown step '{action_name}' failed on {request.param}: {exc}")
