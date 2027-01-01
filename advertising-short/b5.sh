#!/bin/sh
# Cloud: run Blender 5.3.0 headless (same version as the laptop). Usage: sh b5.sh scene.py
exec env VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json /home/user/blender-5.3.0-linux-x64/blender -b --gpu-backend vulkan -P "$@"
