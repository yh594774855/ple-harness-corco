# Copyright 2026 corco
# Licensed under the Apache License, Version 2.0 (see LICENSE).
"""Entrypoint: serves `harness.solve` over the PLE serve protocol on `$PORT`."""

import harness
import taskbridge

if __name__ == "__main__":
  taskbridge.run(harness.solve)
