"""Stage 3: run one reconstruction model on its public ZeroGPU Space.

Usage: run_space.py {pshuman|trellis2|hunyuan3d_mv|lhmpp} [--seed N]
Every call is appended to outputs/runs.jsonl, failures included. Nothing is simulated:
if the Space errors, the record says so and no asset is written.
NOTE: this uploads the prepared (AI-generated) views to a third-party Space.
"""
import argparse, json, shutil, time, traceback
from datetime import datetime, timezone, timedelta
from pathlib import Path
from gradio_client import Client, handle_file

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "assets/generated_views"


def files_in(x):
    if isinstance(x, dict):
        for y in x.values(): yield from files_in(y)
    elif isinstance(x, (list, tuple)):
        for y in x: yield from files_in(y)
    elif isinstance(x, str) and len(x) < 1000 and "\n" not in x and Path(x).is_file():
        yield x


def pshuman(seed):
    c = Client("https://fffiloni-pshuman.hf.space", verbose=False)
    return c.predict(input_pil=handle_file(str(V/"body_front.png")), remove_bg=False, api_name="/process_image")


def trellis2(seed):
    c = Client("https://microsoft-trellis-2.hf.space", verbose=False)
    c.predict(api_name="/start_session")
    img = c.predict(input=handle_file(str(V/"body_front.png")), api_name="/preprocess_image")
    path = img["path"] if isinstance(img, dict) else img
    return c.predict(image=handle_file(path), seed=seed, resolution="1024",
                     decimation_target=300000, texture_size=2048, api_name="/generate_glb")


def hunyuan3d_mv(seed):
    c = Client("https://tencent-hunyuan3d-2mv.hf.space", verbose=False)
    f = lambda n: handle_file(str(V/f"{n}.png"))
    return c.predict(mv_image_front=f("body_front"), mv_image_back=f("body_back"), mv_image_left=f("body_left"),
                     steps=30, guidance_scale=5.0, seed=seed, octree_resolution=384, check_box_rembg=False,
                     randomize_seed=False, api_name="/shape_generation")


def lhmpp(seed):
    c = Client("https://lingteng-lhmpp.hf.space", verbose=False)
    ep = next(e for e in c.view_api(return_format="dict")["named_endpoints"]["/core_fn"]["parameters"]
              if e["parameter_name"] == "video_params")
    motion = ep["parameter_default"]["video"]
    imgs = [{"image": handle_file(str(V/f"{n}.png")), "caption": None}
            for n in ("body_front", "body_three_quarter", "body_left", "body_back")]
    vid = {"video": motion, "subtitles": None}
    c.predict(input_image=imgs, api_name="/assert_input_image")
    c.predict(api_name="/prepare_working_dir")
    return c.predict(image=imgs, video=vid, ref_view=4, video_params=vid, visualized_center=False,
                     motion_size=60, render_fps=30, api_name="/core_fn")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model", choices=["pshuman", "trellis2", "hunyuan3d_mv", "lhmpp"])
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    out = ROOT / "outputs" / a.model
    rec = dict(model=a.model, seed=a.seed, start=datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"))
    t = time.time()
    try:
        r = globals()[a.model](a.seed)
        out.mkdir(parents=True, exist_ok=True)
        saved = []
        for i, f in enumerate(dict.fromkeys(files_in(r))):
            dst = out / f"{i}_{Path(f).name}"
            shutil.copy(f, dst); saved.append([dst.name, dst.stat().st_size])
        rec.update(ok=bool(saved), files=saved)
        rec["raw"] = str([x for x in r if isinstance(x, dict)] if isinstance(r, (list, tuple)) else r)[:600]
    except Exception as e:
        rec.update(ok=False, error=f"{type(e).__name__}: {e}"[:800])
        traceback.print_exc()
    rec["seconds"] = round(time.time() - t, 1)
    with open(ROOT / "outputs/runs.jsonl", "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(json.dumps(rec, indent=1, ensure_ascii=False))
    raise SystemExit(0 if rec["ok"] else 1)


if __name__ == "__main__":
    main()
