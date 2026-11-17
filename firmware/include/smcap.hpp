#pragma once
#include <Arduino.h>
#include <SD.h>

struct CaptureHeader {
    int schema_version = 1;
    String site_id;
    String machine_id;
    String sensor_id;
    String sensor_model;
    String mount_position;
    int fs_hz;
    int n_samples;
    float accel_range_g;
    float lsb_per_g;
    int filter_setting;
    String firmware_git_hash;
    String rtc_utc_start;
    String trigger_reason;
};