#!/usr/bin/env python3
#
# SPDX-License-Identifier: Apache-2.0
#

import runpy
import sys
from pathlib import Path

if __name__ == '__main__':
    device_dir = Path(__file__).resolve().parent
    sys.path.insert(0, str(device_dir.parents[2] / 'tools/extract-utils'))
    sys.argv.insert(1, '--regenerate_makefiles')
    runpy.run_path(str(device_dir / 'extract-files.py'), run_name='__main__')
