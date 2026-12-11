import json
import logging

# from lxml import etree
import lxml.etree as etree
from ncclient import manager
from ncclient.operations.rpc import RPCError

from src.core.base_dut import BaseDUT

logger = logging.getLogger(__name__)


class NetconfDUT_vendor1(BaseDUT):
    """NETCONF implementation of the DUT using ncclient and lxml."""

    def __init__(self, name, ip, netconf_port, user, password):
        super().__init__(name, ip, user, password)
        self.port = netconf_port
        self.ns = {"office": "urn:example:smart-office"}
        # self.connect()

    def connect(self) -> None:
        self.connection = manager.connect(host=self.ip, port=self.port, username=self.user, password=self.password,
                                          hostkey_verify=False, timeout=30, keepalive=30)
        logger.info(f'NETCONF connection to {self.ip}:{self.port} successfully!')

    def disconnect(self) -> None:
        self.connection.close_session()

    def system_enabled_get(self) -> bool:
        """
        Retrieves the system enabled status from the DUT.

        Usage:
            <dut_name>.system_enabled_get()
        """
        xpath_filter = '//office:system-enabled'
        ns_xpath_filter = (self.ns, xpath_filter)
        result_ele = self.connection.get(filter=('xpath', ns_xpath_filter)).data_ele
        logger.debug(etree.tostring(result_ele, pretty_print=True, encoding='unicode'))

        enabled_elem = result_ele.xpath(xpath_filter, namespaces=self.ns)[0].text

        if enabled_elem.lower() == "true":
            return True
        else:
            return False

    def system_enabled_configure(self, enabled: bool, operation: str = 'merge') -> None:
        """
        Configures the system enabled status in the DUT.

        Args:
            enabled (bool): The enabled status to configure.
            operation (str): The operation to perform. Defaults to 'merge'.

        Usage:
            <dut_name>.system_enabled_configure(<enabled>)
        """

        if enabled not in [True, False]:
            raise ValueError(f"Invalid enabled value:  {enabled}.\nIt should be:  True  or  False.")

        value = "true" if enabled else "false"
        config_xml = f"""
            <config xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
                <datacenter-access xmlns="urn:example:smart-office">
                    <system-enabled>{value}</system-enabled>
                </datacenter-access>
            </config>
            """
        logger.info(f"Configuring system enabled to  {value}")
        self.connection.edit_config(target="running", config=config_xml, default_operation=operation)

    def security_door_configure(self, door_id: str, description: str, clearance: str, operation: str = 'merge') -> None:
        """
        Configures a security door in the DUT.

        Args:
            door_id (str): The ID of the door to configure.
            description (str): The description of the door.
            clearance (str): The clearance level of the door.
            operation (str): The operation to perform. Defaults to 'merge'.

        Usage:
            <dut_name>.security_door_configure(<door_id>, <description>, <clearance>)
        """

        if clearance not in ['guest', 'engineer', 'administrator']:
            raise ValueError(f"Invalid clearance: {clearance}.\nIt should be one of: guest, engineer or administrator")

        config_xml = f"""
            <config xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
                <datacenter-access xmlns="urn:example:smart-office">
                    <security-door>
                        <door-id>{door_id}</door-id>
                        <description>{description}</description>
                        <allowed-clearance-level>{clearance}</allowed-clearance-level>
                    </security-door>
                </datacenter-access>
            </config>
            """
        logger.info(f"Configuring security door  {door_id}  with description  {description}  and clearance  \
                     {clearance}")
        self.connection.edit_config(target="running", config=config_xml, default_operation=operation)

    def security_door_get(self, door_id: str) -> list:
        """
        Retrieves security details for a specific door or for all doors.

        Args:
            door_id (str): The ID of the door to retrieve or 'all' for a list of all doors available.

        Usage:
            <dut_name>.security_door_get('<door_id>')
        """
        if door_id in ['all', 'ALL', 'All']:
            xpath_filter = '//office:security-door'
        else:
            xpath_filter = f'//office:security-door[office:door-id="{door_id}"]'

        ns_xpath_filter = (self.ns, xpath_filter)
        result_ele = self.connection.get_config(source="running", filter=("xpath", ns_xpath_filter)).data_ele
        logger.debug(etree.tostring(result_ele, pretty_print=True, encoding='unicode'))

        door_elem = result_ele.xpath(xpath_filter, namespaces=self.ns)

        if not door_elem:
            return []

        doors = []
        for door in door_elem:
            doors.append({
                "door-id": door.find('office:door-id', namespaces=self.ns).text,
                "description": door.find('office:description', namespaces=self.ns).text,
                "allowed-clearance-level": door.find('office:allowed-clearance-level', namespaces=self.ns).text
            })
        logger.debug(json.dumps(doors, indent=4, ensure_ascii=False))
        return doors

    def security_door_delete(self, door_id: str) -> None:
        """
        Deletes a specific security door configuration.

        Args:
            door_id (str): The ID of the door to be deleted.

        Usage:
            <dut_name>.security_door_delete('<door_id>')
        """

        config_xml = f"""
            <config xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
                <datacenter-access xmlns="urn:example:smart-office" xmlns:nc="urn:ietf:params:xml:ns:netconf:base:1.0">
                    <security-door nc:operation="delete">
                        <door-id>{door_id}</door-id>
                    </security-door>
                </datacenter-access>
            </config>
            """
        logger.info(f"Deleting security door {door_id}")

        try:
            self.connection.edit_config(target="running", config=config_xml, default_operation="none")

            logger.info(f"Security door {door_id} successfully deleted")

        except RPCError as error:
            if "does not exist" in str(error):
                logger.warning(f"Security door {door_id} does not exist. Nothing to delete.")
            else:
                logger.error(f"Failed to delete security door {door_id}: {error}")
                raise

    def system_status_get(self) -> dict:
        """
        Retrieves the system status information.

        Returns:
            dict: A dictionary containing the system status information.

        Usage:
            <dut_name>.system_status_get()
        """
        xpath_filter = "/office:system-status"
        ns_xpath_filter = (self.ns, xpath_filter)
        result_ele = self.connection.get(filter=("xpath", ns_xpath_filter)).data_ele
        logger.debug(etree.tostring(result_ele, pretty_print=True, encoding='unicode'))

        # Different ways to get the data at the same level
        active_connections = result_ele.xpath('//office:active-connections/text()', namespaces=self.ns)[0]
        last_badge_scanned = result_ele.xpath('//office:last-badge-scanned', namespaces=self.ns)[0].text

        system_status = {
                "active-connections": int(active_connections) if active_connections is not None else None,
                "last-badge-scanned": str(last_badge_scanned) if last_badge_scanned is not None else None
        }

        logger.debug(json.dumps(system_status, indent=4, ensure_ascii=False))
        return system_status
