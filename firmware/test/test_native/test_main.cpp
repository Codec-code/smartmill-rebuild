#include <unity.h>
#include "features.hpp"

void test_rms_zeros() {
    int16_t data[] = {0, 0, 0, 0};
    TEST_ASSERT_EQUAL_DOUBLE(0.0, calculate_rms(data, 4));
}

void test_rms_constant() {
    int16_t data[] = {2, 2, 2, 2};
    TEST_ASSERT_EQUAL_DOUBLE(2.0, calculate_rms(data, 4));
}

void test_rms_sine_wave() {
    // A simple approximation: 10, 0, -10, 0 -> RMS should be 10
    int16_t data[] = {10, 0, -10, 0};
    
    // Use TEST_ASSERT_DOUBLE_WITHIN(delta, expected, actual)
    TEST_ASSERT_DOUBLE_WITHIN(0.001, 7.071, calculate_rms(data, 4)); 
}

void test_kurtosis_gaussian() {
    // Hard to make perfect Gaussian with just 4 points, 
    // but a perfectly uniform distribution has kurtosis around -1.2
    int16_t data[] = {10, -10, 10, -10};
    double k = calculate_kurtosis(data, 4);
    TEST_ASSERT_TRUE(k < 0.0); 
}

int main(int argc, char **argv) {
    UNITY_BEGIN();
    RUN_TEST(test_rms_zeros);
    RUN_TEST(test_rms_constant);
    RUN_TEST(test_rms_sine_wave);
    RUN_TEST(test_kurtosis_gaussian);
    return UNITY_END();
}