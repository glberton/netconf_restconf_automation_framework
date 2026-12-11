import pytest

pytestmark = [pytest.mark.netconf, pytest.mark.restconf_json, pytest.mark.restconf_xml, pytest.mark.vendor1]

DOOR_ID = "DOOR-04"
DESCRIPTION = "QA Test Door"
CLEARANCE = "administrator"


@pytest.fixture
def clean_test_door(dut):
    """Ensures DOOR-04 does not exist before and after a test that manipulates it."""
    dut.security_door_delete(DOOR_ID)
    yield
    dut.security_door_delete(DOOR_ID)


def test_system_enabled(dut):
    """Tests retrieving and toggling the system-enabled configuration status."""
    initial_state = dut.system_enabled_get()
    assert isinstance(initial_state, bool)

    dut.system_enabled_configure(False)
    system_state = dut.system_enabled_get()
    assert system_state is False

    dut.system_enabled_configure(True)
    system_state = dut.system_enabled_get()
    assert system_state is True


def test_read_all_security_doors(dut):
    """Reads all configured security doors and validates required fields."""
    doors = dut.security_door_get("all")

    assert isinstance(doors, list)

    for door in doors:
        assert "door-id" in door
        assert "description" in door
        assert "allowed-clearance-level" in door


def test_security_door_lifecycle(dut, clean_test_door):
    """
    Tests the complete lifecycle of a security door:

    1. Confirm that the door does not exist.
    2. Create the door.
    3. Confirm that the door was created.
    4. Delete the door.
    5. Confirm that the door no longer exists.
    """
    # Step 1: Confirm door does not exist
    doors = dut.security_door_get(DOOR_ID)
    assert doors == [], f"{DOOR_ID} already exists"

    # Step 2: Create door
    dut.security_door_configure(DOOR_ID, DESCRIPTION, CLEARANCE)

    # Step 3: Confirm door was created
    doors = dut.security_door_get(DOOR_ID)
    assert len(doors) == 1
    assert doors[0]["door-id"] == DOOR_ID
    assert doors[0]["description"] == DESCRIPTION
    assert doors[0]["allowed-clearance-level"] == CLEARANCE

    # Step 4: Delete door
    dut.security_door_delete(DOOR_ID)

    # Step 5: Confirm door no longer exists
    doors = dut.security_door_get(DOOR_ID)
    assert doors == [], f"{DOOR_ID} was not deleted"


def test_security_door_invalid_clearance(dut):
    """Ensures invalid clearance levels are rejected with ValueError."""
    with pytest.raises(ValueError):
        dut.security_door_configure(DOOR_ID, DESCRIPTION, clearance="super_admin")


def test_system_status(dut):
    """Tests retrieving operational system status fields and their normalized types."""
    system_status = dut.system_status_get()

    assert isinstance(system_status, dict)
    assert "active-connections" in system_status
    assert "last-badge-scanned" in system_status

    active_connections = system_status["active-connections"]
    last_badge = system_status["last-badge-scanned"]

    assert active_connections is None or isinstance(active_connections, int)
    if isinstance(active_connections, int):
        assert active_connections >= 0

    assert last_badge is None or isinstance(last_badge, str)
