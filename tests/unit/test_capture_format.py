"""Unit tests for the capture format (SM-011)."""

from pathlib import Path

import numpy as np
import pytest

from smartmill.store.capture_format import CaptureHeader, read_smcap, write_smcap


@pytest.fixture
def dummy_header() -> CaptureHeader:
    return CaptureHeader(
        site_id="site_a",
        machine_id="hammer_mill",
        sensor_id="accel_01",
        sensor_model="MPU6050",
        mount_position="motor_de",
        axis_map=["ax", "ay", "az"],
        fs_hz=1000,
        n_samples=100,
        accel_range_g=2.0,
        lsb_per_g=16384.0,
        filter_setting=94,
        calib_offsets=[0.0, 0.0, 0.0],
        firmware_git_hash="abc1234",
        rtc_utc_start="2026-11-13T12:00:00Z",
        trigger_reason="manual",
    )


@pytest.fixture
def dummy_data() -> np.ndarray:
    # 100 samples, 3 axes, random int16 values
    return np.random.randint(-32768, 32767, size=(100, 3), dtype=np.int16)


def test_round_trip(tmp_path: Path, dummy_header: CaptureHeader, dummy_data: np.ndarray) -> None:
    """Test that writing and reading produces the exact same data."""
    filepath = tmp_path / "test_capture.smcap"

    write_smcap(filepath, dummy_header, dummy_data)

    assert filepath.exists()
    assert filepath.stat().st_size > 0

    # Read it back
    read_header, read_data = read_smcap(filepath)

    assert read_header.site_id == dummy_header.site_id
    assert read_header.n_samples == dummy_header.n_samples
    assert np.array_equal(read_data, dummy_data)


def test_crc_corruption(tmp_path: Path, dummy_header: CaptureHeader, dummy_data: np.ndarray) -> None:
    """Test that flipping a byte in the payload raises a CRC error."""
    filepath = tmp_path / "test_corrupt.smcap"
    write_smcap(filepath, dummy_header, dummy_data)

    # Corrupt one byte in the middle of the file
    with open(filepath, "r+b") as f:
        f.seek(filepath.stat().st_size // 2)
        f.write(b"\xFF") # Overwrite a byte

    with pytest.raises(ValueError, match="CRC32 mismatch"):
        read_smcap(filepath)


def test_invalid_magic(tmp_path: Path) -> None:
    """Test that a file without the SMCAP1 magic number is rejected."""
    filepath = tmp_path / "bad.smcap"
    with open(filepath, "wb") as f:
        f.write(b"NOTSMCAP" + b"\x00" * 100)

    with pytest.raises(ValueError, match="Magic number mismatch"):
        read_smcap(filepath)
