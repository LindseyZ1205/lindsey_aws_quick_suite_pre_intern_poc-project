# -*- coding: utf-8 -*-
# mise description="Build Lambda layer in Docker container (local build only, no upload/publish)"

from lindsey_aws_quick_suite_pre_intern_poc.api import one

one.build_lambda_layer_only()
