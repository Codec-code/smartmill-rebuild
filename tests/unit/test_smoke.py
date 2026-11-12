"""Smoke test: the package imports and the version is set.

This test exists to verify that the test harness itself is working.
It is not a real test of behavior; it will be joined by real tests in SM-003.
"""


def test_import_smartmill() -> None:
    import smartmill

    assert smartmill.__version__ == "0.1.0"
