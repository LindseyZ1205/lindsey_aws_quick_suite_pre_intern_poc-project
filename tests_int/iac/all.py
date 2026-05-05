# -*- coding: utf-8 -*-

"""
Run all infrastructure integration tests.
"""

if __name__ == "__main__":
    from lindsey_aws_quick_suite_pre_intern_poc.tests import run_unit_test

    run_unit_test(
        __file__,
        is_folder=True,
    )
