#include "features.hpp"
#include <cmath>

double calculate_rms(const int16_t* data, size_t length) {
    if (length == 0) return 0.0;
    double sum_sq = 0.0;
    for (size_t i = 0; i < length; ++i) {
        sum_sq += static_cast<double>(data[i]) * static_cast<double>(data[i]);
    }
    return std::sqrt(sum_sq / length);
}

double calculate_kurtosis(const int16_t* data, size_t length) {
    if (length < 4) return 0.0; // Not enough data
    
    // 1. Calculate mean
    double sum = 0.0;
    for (size_t i = 0; i < length; ++i) sum += data[i];
    double mean = sum / length;

    // 2. Calculate 2nd and 4th moments
    double m2 = 0.0;
    double m4 = 0.0;
    for (size_t i = 0; i < length; ++i) {
        double diff = data[i] - mean;
        m2 += diff * diff;
        m4 += diff * diff * diff * diff;
    }
    m2 /= length;
    m4 /= length;

    if (m2 == 0.0) return 0.0;
    
    // 3. Kurtosis (Fisher's definition, normal = 0.0)
    // Note: We subtract 3.0 to center it at 0 for a Gaussian signal
    return (m4 / (m2 * m2)) - 3.0; 
}