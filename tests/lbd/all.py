# -*- coding: utf-8 -*-

"""
Run all Lambda handler unit tests with coverage scoped to ``lbd/``.
"""

if __name__ == "__main__":
    from lindsey_aws_quick_suite_pre_intern_poc.tests import run_cov_test

    run_cov_test(
        __file__,
        "lindsey_aws_quick_suite_pre_intern_poc.lbd",
        is_folder=True,
        preview=False,
    )
