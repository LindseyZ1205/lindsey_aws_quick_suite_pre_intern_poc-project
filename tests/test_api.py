# -*- coding: utf-8 -*-

"""
Smoke test for the public API module.

Verifies that ``lindsey_aws_quick_suite_pre_intern_poc.api`` can be imported without errors.
This catches broken re-exports, missing dependencies, and import-time
exceptions early — before any functional tests run.
"""

from lindsey_aws_quick_suite_pre_intern_poc import api


def test():
    _ = api


if __name__ == "__main__":
    from lindsey_aws_quick_suite_pre_intern_poc.tests import run_cov_test

    run_cov_test(
        __file__,
        "lindsey_aws_quick_suite_pre_intern_poc.api",
        preview=False,
    )
