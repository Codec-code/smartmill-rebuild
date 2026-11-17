"""Binary capture format (.smcap) writer and reader."""

import json
import os
import struct
import zlib

import numpy as np
from pydantic import BaseModel

MAGIC = b"SMCAP1\n"
MAGIC_LEN = 7
HEADER_LEN_SIZE = 4
CRC_SIZE = 4


class CaptureHeader(BaseModel):
    """The metadata required for every raw vibration burst."""
    schema_version: int = 1
    site_id: str
    machine_id: str
    sensor_id: str
    sensor_model: str
    mount_position: str
    axis_map: list[str]  # e.g., ["ax", "ay", "az"]
    fs_hz: int
    n_samples: int
    accel_range_g: float
    lsb_per_g: float
    filter_setting: int
    calib_offsets: list[float]
    firmware_git_hash: str
    rtc_utc_start: str  # ISO8601 string
    trigger_reason: str
    state_label_operator: str | None = None
    notes: str | None = None


def write_smcap(filepath: str | os.PathLike, header: CaptureHeader, data: np.ndarray) -> None:
    """Write a binary .smcap file with header, payload, and CRC32."""
    # Ensure data is int16 little-endian interleaved
    if data.dtype != np.int16:
        raise ValueError("Data must be int16.")

    # Validate that data matches the header expectations
    expected_shape = (header.n_samples, len(header.axis_map))
    if data.shape != expected_shape:
        raise ValueError(f"Data shape {data.shape} does not match header {expected_shape}.")

    # 1. Serialize header to JSON bytes
    header_json = header.model_dump_json().encode("utf-8")
    header_len = len(header_json)

    # 2. Convert payload to little-endian bytes
    payload_bytes = data.astype("<i2").tobytes()

    # 3. Calculate CRC32 of (header + payload)
    crc = zlib.crc32(header_json + payload_bytes) & 0xFFFFFFFF

    # 4. Write file
    with open(filepath, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<I", header_len))
        f.write(header_json)
        f.write(payload_bytes)
        f.write(struct.pack("<I", crc))


def read_smcap(filepath: str | os.PathLike) -> tuple[CaptureHeader, np.ndarray]:
    """Read a .smcap file, verify CRC32, and return header and data."""
    file_size = os.path.getsize(filepath)

    with open(filepath, "rb") as f:
        # 1. Verify Magic Number
        magic = f.read(MAGIC_LEN)
        if magic != MAGIC:
            raise ValueError("Not a valid SMCAP file: Magic number mismatch.")

        # 2. Read Header Length
        header_len_bytes = f.read(HEADER_LEN_SIZE)
        if len(header_len_bytes) != HEADER_LEN_SIZE:
            raise ValueError("File too short to contain header length.")
        header_len = struct.unpack("<I", header_len_bytes)[0]

        # 3. Read Header JSON
        header_bytes = f.read(header_len)
        header_dict = json.loads(header_bytes.decode("utf-8"))
        header = CaptureHeader(**header_dict)

        # 4. Read Payload
        # Total size = magic(7) + len(4) + header + payload + crc(4)
        payload_len = file_size - MAGIC_LEN - HEADER_LEN_SIZE - header_len - CRC_SIZE
        payload_bytes = f.read(payload_len)

        # 5. Read and Verify CRC
        crc_bytes = f.read(CRC_SIZE)
        expected_crc = struct.unpack("<I", crc_bytes)[0]
        actual_crc = zlib.crc32(header_bytes + payload_bytes) & 0xFFFFFFFF

        if actual_crc != expected_crc:
            raise ValueError("CRC32 mismatch: file is corrupted.")

    # 6. Parse payload to numpy array
    data = np.frombuffer(payload_bytes, dtype="<i2")
    data = data.reshape((header.n_samples, len(header.axis_map)))

    return header, data
