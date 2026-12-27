# Nap bien moi truong:  . cong_cu/moi_truong.sh     Thu muc lam viec tam: $LAM (mac dinh ~/.nhan-vat)
export LAM=${LAM:-$HOME/.nhan-vat}; cd "$(git rev-parse --show-toplevel)/digital-human-reconstruction"; D_=$PWD/du_lieu
export PY=$LAM/venv/bin/python B_WORK=$LAM/b T1_WORK=$LAM/t1 MPFB_SRC=$D_/mpfb ICT=$D_/ict FLM=$LAM/m/face_landmarker.task SFACE=$LAM/m/sface.onnx YUNET=$D_/yunet.onnx FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
mkdir -p $B_WORK $T1_WORK $LAM/m; cp --update=none $D_/*.npz $D_/*.png $B_WORK/; cp --update=none $D_/t1/*.npz $T1_WORK/
