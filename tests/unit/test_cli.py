"""Unit tests for the CLI (SM-019)."""

from typer.testing import CliRunner

from smartmill.cli import app

runner = CliRunner()

def test_twin_card_cli_success() -> None:
    """Test that the twin-card command runs successfully."""
    # Add "twin-card" to the list of arguments
    result = runner.invoke(app, ["twin-card", "--machine", "hammer_mill"])

    # Check exit code is 0 (success)
    assert result.exit_code == 0

    # Check that the output contains expected JSON keys
    assert '"machine_id": "hammer_mill"' in result.stdout
    assert '"machine_name": "22 kW Hammer Mill (Y2-180L-4)"' in result.stdout
    assert '"status": "Not Commissioned"' in result.stdout
    assert '"collisions": []' in result.stdout  # At 8192 samples, no collisions


def test_twin_card_cli_invalid_machine() -> None:
    """Test that an invalid machine ID fails gracefully."""
    # Add "twin-card" to the list of arguments
    result = runner.invoke(app, ["twin-card", "--machine", "does_not_exist"])

    # Check exit code is 1 (error)
    assert result.exit_code == 1
    assert "Error: Machine model 'does_not_exist' not found" in result.stderr
