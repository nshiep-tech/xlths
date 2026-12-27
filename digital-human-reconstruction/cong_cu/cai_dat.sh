#!/bin/bash
# Cai moi truong dung mo hinh (chi CPU, vai phut). Chay mot lan moi may:  bash cong_cu/cai_dat.sh      Them torch de tu nan: TORCH=1
set -e; . "$(dirname "$0")/moi_truong.sh"
[ -x $PY ] || python3.13 -m venv $LAM/venv
$PY -m pip install -q bpy==5.3.1 numpy==2.5.3 scipy==1.18.1 numba==0.68.1 mediapipe==1.5.0 opencv-contrib-python==5.1.0.95 ${TORCH:+torch==2.16.0}
t() { [ -s $1 ] || curl -fsSL -o $1 "$2"; }
t $FLM https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task &
t $SFACE https://huggingface.co/opencv/face_recognition_sface/resolve/main/face_recognition_sface_2021dec.onnx &
(cd viewer && [ -d node_modules/three ] || npm ci --silent) & wait; ls -la $LAM/m; echo "XONG. Tiep: bash cong_cu/dung_lai.sh"
