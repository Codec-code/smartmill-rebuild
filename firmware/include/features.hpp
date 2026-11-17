#pragma once
#include <cstddef>
#include <cstdint>

// Calculate the Root Mean Square of a signal
double calculate_rms(const int16_t* data, size_t length);

// Calculate the Kurtosis of a signal
double calculate_kurtosis(const int16_t* data, size_t length);