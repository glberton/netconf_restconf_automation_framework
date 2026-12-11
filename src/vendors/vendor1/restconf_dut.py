import json
import logging

import lxml.etree as etree
import requests

from src.core.base_dut import BaseDUT

logger = logging.getLogger(__name__)


class RestconfDUT_vendor1(BaseDUT):
    """RESTCONF implementation of the DUT supporting both JSON and XML payloads."""
    def __init__(self, name, ip, restconf_port, user, password, payload_format="json"):
        super().__init__(name, ip, user, password)
        self.base_url = f"http://{ip}:{restconf_port}/restconf"
        self.payload_format = payload_format.lower()

        self.session = requests.Session()
        self.session.auth = (user, password)

        # Configures headers based on the chosen format (RFC 8040 standards)
        if self.payload_format == "xml":
            self.session.headers.update({
                "Content-Type": "application/yang-data+xml",
                "Accept": "application/yang-data+xml"
            })
            self.ns = {"office": "urn:example:smart-office"}
        else:
            self.session.headers.update({
                "Content-Type": "application/yang-data+json",
                "Accept": "application/yang-data+json"
            })

    def connect(self):
        logger.info('"Connect" is not applicable for RESTCONF')
        pass

    def disconnect(self):
        logger.info('"Disconnect" is not applicable for RESTCONF')
        pass

    def system_enabled_get(self) -> bool:
        """
        Retrieves the system enabled status.

        Usage:
        <dut_name>.system_enabled_get()
        """
        url = f"{self.base_url}/ds/ietf-datastores:running/smart-office:datacenter-access"
        response = self.session.get(url)
        response.raise_for_status()

        if self.payload_format == "xml":
            xml_root = etree.fromstring(response.content)
            logger.debug(etree.tostring(xml_root, pretty_print=True, encoding='unicode'))
            enabled_elem = xml_root.xpath('//office:system-enabled', namespaces=self.ns)[0].text
            if enabled_elem.lower() == "true":
                return True
            else:
                return False
        else:
            data = response.json()
            logger.debug(json.dumps(data, indent=4, ensure_ascii=False))
            enabled_elem = data.get("smart-office:datacenter-access", {}).get("system-enabled")
            return enabled_elem

    def system_enabled_configure(self, enabled: bool) -> None:
        """
        Configures the system enabled status.

        Args:
            enabled (bool): The enabled status to configure.

        Usage:
            <dut_name>.system_enabled_configure(<enabled>)
        """

        if enabled not in [True, False]:
            raise ValueError(f"Invalid enabled value:  {enabled}.\nIt should be:  True  or  False.")

        url = f"{self.base_url}/data/smart-office:datacenter-access"

        if self.payload_format == "xml":
            value = "true" if enabled else "false"
            payload = f"""
            <datacenter-access xmlns="urn:example:smart-office">
                <system-enabled>{value}</system-enabled>
            </datacenter-access>
            """
            response = self.session.patch(url, data=payload)
        else:
            # value = "true" if enabled else "false"
            payload = {
                "smart-office:datacenter-access": {
                    "system-enabled": enabled
                }
            }
            response = self.session.patch(url, json=payload)

        response.raise_for_status()
        logger.info(f"System enabled status successfully configured to {enabled}")

    def security_door_configure(self, door_id: str, description: str, clearance: str, operation: str = 'merge') -> None:
        """
        Configures a security door.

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

        url = f"{self.base_url}/data/smart-office:datacenter-access"

        if self.payload_format == "xml":
            payload = f"""
            <datacenter-access xmlns="urn:example:smart-office">
              <security-door>
                <door-id>{door_id}</door-id>
                <description>{description}</description>
                <allowed-clearance-level>{clearance}</allowed-clearance-level>
              </security-door>
            </datacenter-access>
            """
            logger.debug(payload)
            response = self.session.patch(url, data=payload)
        else:
            payload = {
                "smart-office:datacenter-access": {
                    "security-door": [
                        {
                            "door-id": door_id,
                            "description": description,
                            "allowed-clearance-level": clearance
                        }
                    ]
                }
            }
            logger.debug(payload)
            response = self.session.patch(url, json=payload)

        response.raise_for_status()

    def security_door_get(self, door_id: str) -> list:
        """
        Retrieves security details for a specific door or for all doors.

        Args:
            door_id (str): ID of the door to retrieve or 'all' for a list of all doors available.

        Usage:
            <dut_name>.security_door_get('<door_id>')
        """
        if door_id in ['all', 'ALL', 'All']:
            url = f"{self.base_url}/ds/ietf-datastores:running/smart-office:datacenter-access?fields=security-door"
        else:
            url = f"{self.base_url}/ds/ietf-datastores:running/smart-office:datacenter-access/security-door={door_id}"

        try:
            response = self.session.get(url)
            response.raise_for_status()
        except requests.exceptions.HTTPError:
            if door_id in ['all', 'ALL', 'All']:
                logger.warning("No doors found")
            else:
                logger.warning(f"Door {door_id} not found")
            return []

        if self.payload_format == "xml":
            xml_root = etree.fromstring(response.content)
            logger.debug(etree.tostring(xml_root, pretty_print=True, encoding='unicode'))
            xpath_filter = '//office:security-door'
            # xpath_filter = f'//office:security-door[office:door-id="{door_id}"]'
            door_elem = xml_root.xpath(xpath_filter, namespaces=self.ns)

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
        else:
            data = response.json()
            logger.debug(json.dumps(data, indent=4, ensure_ascii=False))
            doors = data.get("smart-office:datacenter-access", {}).get("security-door", [])
            return doors if doors else []

    def security_door_delete(self, door_id: str) -> None:
        """
        Deletes a specific security door configuration.

        Args:
            door_id (str): ID of the door to delete.

        Usage:
            <dut_name>.security_door_delete('<door_id>')
        """

        url = f"{self.base_url}/data/smart-office:datacenter-access/security-door={door_id}"

        logger.info(f"Deleting security door {door_id}")

        response = self.session.delete(url)

        if response.status_code == 404:
            logger.warning(f"Security door {door_id} does not exist. Nothing to delete.")
            return

        response.raise_for_status()

        logger.info(f"Security door {door_id} successfully deleted")

    def system_status_get(self) -> dict:
        """
        Retrieves the system status information with normalized field types.

        Returns:
            dict: A dictionary containing the system status information.

        Usage:
            <dut_name>.system_status_get()
        """
        url = f"{self.base_url}/ds/ietf-datastores:operational/smart-office:system-status"

        response = self.session.get(url)
        response.raise_for_status()

        if self.payload_format == 'xml':
            xml_root = etree.fromstring(response.content)
            logger.debug(etree.tostring(xml_root, pretty_print=True, encoding='unicode'))
            active_connections = xml_root.xpath('//office:active-connections', namespaces=self.ns)[0].text
            last_badge_scanned = xml_root.xpath('//office:last-badge-scanned', namespaces=self.ns)[0].text
            system_status = {
                "active-connections": int(active_connections) if active_connections is not None else None,
                "last-badge-scanned": str(last_badge_scanned) if last_badge_scanned is not None else None
            }
        else:
            data = response.json()
            logger.debug(json.dumps(data, indent=4, ensure_ascii=False))

            active_connections = data.get("smart-office:system-status", {}).get("active-connections")
            last_badge_scanned = data.get("smart-office:system-status", {}).get("last-badge-scanned")

            system_status = {
                "active-connections": int(active_connections) if active_connections is not None else None,
                "last-badge-scanned": str(last_badge_scanned) if last_badge_scanned is not None else None
            }

        logger.debug(json.dumps(system_status, indent=4, ensure_ascii=False))
        return system_status
