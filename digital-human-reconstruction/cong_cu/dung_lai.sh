#!/bin/bash
# Dung lai mo hinh ra $B_WORK/sk.glb, cham diem, chup anh soi. khoang 2 phut.   CHOT=1: chep vao hai trang xem.
. "$(dirname "$0")/moi_truong.sh"; set -e -o pipefail
# DAU=1: dung lai ca dau (them khoang 2 phut); chi can khi sua t1_face/
if [ -n "$DAU" ]; then $PY t1_face/skin.py 2>&1 | grep -E "rror|phu anh"; $PY t1_face/bake.py $B_WORK/dau0.glb 2>&1 | grep -E "rror|GLB MB"; $PY chuyen_dong/xuong_toc.py $B_WORK/dau0.glb viewer_dau/dau.glb; node cong_cu/can_dau.js viewer_dau/dau.glb $B_WORK/dau.png; fi
$PY body/xuat.py $B_WORK/goc.glb 2>&1 | grep -E "rror|tam giac|tu nan"
$PY chuyen_dong/xuong_phu.py $B_WORK/goc.glb $B_WORK/xp.glb | tail -1
$PY chuyen_dong/sua_khop.py $B_WORK/xp.glb $B_WORK/sk0.glb 2>&1 | grep -E "rror|vai_"
$PY chuyen_dong/xuong_toc.py $B_WORK/sk0.glb $B_WORK/sk.glb
($PY kiem/kiem.py viewer_dau/dau.glb $B_WORK/sk.glb $B_WORK/k1 2>/dev/null | grep -E "^nguoi|so muc" || echo "KIEM LOI") &
($PY cong_cu/can_canh.py $B_WORK/sk.glb $B_WORK/can.png 2>/dev/null || echo "CAN CANH LOI") &
(node cong_cu/chup.js nguoi $B_WORK/sk.glb $B_WORK/nguoi.png || echo "CHUP LOI") &
(node cong_cu/chup.js dong $B_WORK/sk.glb $B_WORK/dong.png || echo "CHUP LOI") & wait
if [ -n "$CHOT" ]; then cp $B_WORK/sk.glb viewer_nguoi/nguoi.glb; cp $B_WORK/sk.glb viewer_dong/nguoi.glb; echo "da chep vao hai trang"; fi
echo "XEM BANG MAT: $B_WORK/{can,nguoi,dong}.png va $B_WORK/k1/nguoi.png"
