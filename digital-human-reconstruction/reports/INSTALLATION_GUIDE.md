# Hướng dẫn cài đặt

Yêu cầu: Linux, Python 3.13, RAM 16 GB, đĩa 20 GB. Nên có CPU hỗ trợ AMX hoặc GPU.

    cd digital-human-reconstruction
    apt-get install -y libegl1 libgles2 libgl1
    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

## Tải mô hình

    mkdir -p models/qa models/hy3d && cd models
    curl -Lo qa/isnet.onnx https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx
    curl -Lo qa/face_landmarker.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task
    curl -Lo qa/pose_heavy.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task
    curl -Lo qa/yunet.onnx https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx
    curl -Lo qa/sface.onnx https://huggingface.co/opencv/face_recognition_sface/resolve/main/face_recognition_sface_2021dec.onnx
    B=https://huggingface.co/tencent/Hunyuan3D-2mv/resolve/main/hunyuan3d-dit-v2-mv-turbo
    curl -Lo hy3d/config.yaml $B/config.yaml
    curl -Lo hy3d/model.fp16.safetensors $B/model.fp16.safetensors      # 4,9 GB
    git clone --depth 1 https://github.com/Tencent-Hunyuan/Hunyuan3D-2 Hunyuan3D-2
    cd ..

## Chạy

    .venv/bin/python agents/orchestrator.py status
    .venv/bin/python agents/orchestrator.py run --from 2 --to 7 --models models/qa --hy3d models/Hunyuan3D-2 --weights models/hy3d

Chỉ làm lại màu và xương: `--from 4`. Đổi ảnh tham chiếu có chủ đích: chạy `orchestrator.py lock` sau khi thay, rồi sửa `configs/views.json`, vị trí cằm trong `scripts/prepare_head.py` và chạy `scripts/estimate_joints.py`.

## Trình xem

    cd viewer && npm install && cd ..
    python3 viewer/build.py outputs/final/character_rigged.glb viewer.html

## Thử mô hình trên GPU miễn phí

    .venv/bin/python pipelines/run_space.py pshuman

Lệnh này gửi ảnh đã tách nền lên máy chủ bên thứ ba. Cần tài khoản Hugging Face để có đủ lượt.
