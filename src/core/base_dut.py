from abc import ABC, abstractmethod


class BaseDUT(ABC):
    """Abstract Base Class (Contract) for any Device Under Test."""

    def __init__(self, name: str, ip: str, user: str, password: str):
        self.name = name
        self.ip = ip
        self.user = user
        self.password = password

    @abstractmethod
    def connect(self) -> None:
        """Connects to the DUT."""

    @abstractmethod
    def disconnect(self) -> None:
        """Disconnects from the DUT."""

    @abstractmethod
    def system_enabled_get(self) -> bool:
        """Retrieves the system-enabled configuration status."""

    @abstractmethod
    def system_enabled_configure(self, enabled: bool, operation: str = 'merge') -> None:
        """Enables or disables the entire electronic lock system."""

    @abstractmethod
    def security_door_configure(self, door_id: str, description: str, clearance: str, operation: str = 'merge') -> None:
        """Creates or updates a security door configuration."""

    @abstractmethod
    def security_door_get(self, door_id: str) -> list[dict]:
        """Retrieves specific security door details or all doors when door_id is 'all'."""

    @abstractmethod
    def security_door_delete(self, door_id: str) -> None:
        """Deletes a specific security door configuration."""

    @abstractmethod
    def system_status_get(self) -> dict:
        """Retrieves the system status information."""
