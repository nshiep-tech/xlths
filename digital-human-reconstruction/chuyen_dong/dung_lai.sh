#!/bin/sh
# Dung lai mo hinh day du: than -> xuong phu -> hinh sua nach -> dat vao hai trang xem. Can bien PY, B_WORK.
set -e
$PY body/xuat.py $B_WORK/goc.glb
$PY chuyen_dong/xuong_phu.py $B_WORK/goc.glb $B_WORK/xp.glb
$PY chuyen_dong/sua_khop.py $B_WORK/xp.glb viewer_nguoi/nguoi.glb
cp viewer_nguoi/nguoi.glb viewer_dong/nguoi.glb
