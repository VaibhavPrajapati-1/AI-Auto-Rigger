"""AI auto-rigging web app. Put this file in the UniRig-main folder and run: python app.py"""
import os
import shutil
import subprocess
import uuid
from pathlib import Path

import gradio as gr

ROOT = Path(__file__).resolve().parent
ALLOWED = {".obj", ".fbx", ".glb", ".vrm"}


def run(script, *args):
    """Run one UniRig script and print its log in the terminal."""
    subprocess.run(["bash", f"launch/inference/{script}", *map(str, args)],
                   cwd=ROOT, check=True, timeout=1800)


def need(path, step):
    # UniRig's scripts can finish "successfully" after an error, so check the file.
    if not (ROOT / path).is_file():
        raise gr.Error(f"{step} failed. Check the terminal for the reason.")
    return str(ROOT / path)


def new_job(upload):
    suffix = Path(upload).suffix.lower()
    if suffix not in ALLOWED:
        raise gr.Error("Upload a GLB, FBX, OBJ or VRM file.")
    job = Path("jobs") / uuid.uuid4().hex[:12]  # unique, so users never share files
    (ROOT / job).mkdir(parents=True)
    model = job / f"model{suffix}"
    shutil.copy(upload, ROOT / model)
    return job, model


def make_skeleton(upload, seed):
    if not upload:
        raise gr.Error("Upload a model first.")
    job, model = new_job(upload)
    skeleton = job / "skeleton.fbx"
    run("generate_skeleton.sh", "--input", model, "--output", skeleton, "--seed", int(seed))
    return need(skeleton, "Skeleton"), {"job": str(job), "model": str(model), "source": upload}


def make_rig(state, upload, edited):
    if not state or state["source"] != upload:
        raise gr.Error("Create a skeleton for this model first.")
    job = Path(state["job"]) / f"rig_{uuid.uuid4().hex[:6]}"
    (ROOT / job).mkdir()
    skeleton = job / "skeleton.fbx"
    shutil.copy(edited or ROOT / state["job"] / "skeleton.fbx", ROOT / skeleton)
    skin, result = job / "skin.fbx", job / "rigged.glb"
    run("generate_skin.sh", "--input", skeleton, "--output", skin)
    need(skin, "Skinning")
    run("merge.sh", "--source", skin, "--target", state["model"], "--output", result)
    path = need(result, "Merging")
    return path, path


with gr.Blocks(title="AI Auto Rigger") as demo:
    gr.Markdown("# AI Auto Rigger\nUpload a model, create its skeleton, then rig it.")
    state = gr.State()
    upload = gr.File(label="3D model (GLB, FBX, OBJ, VRM)", type="filepath")
    seed = gr.Number(label="Seed (change it to try a different skeleton)", value=12345, precision=0)
    skeleton_btn = gr.Button("Create skeleton", variant="primary")
    skeleton_out = gr.File(label="Skeleton (you can fix it in Blender)")
    edited = gr.File(label="Fixed skeleton FBX (optional)", type="filepath", file_types=[".fbx"])
    rig_btn = gr.Button("Rig model", variant="primary")
    preview = gr.Model3D(label="Rigged model preview")
    result = gr.File(label="Download rigged GLB")

    # One GPU job at a time, shared by both buttons
    skeleton_btn.click(make_skeleton, [upload, seed], [skeleton_out, state],
                       concurrency_limit=1, concurrency_id="gpu")
    rig_btn.click(make_rig, [state, upload, edited], [preview, result],
                  concurrency_limit=1, concurrency_id="gpu")

if __name__ == "__main__":
    demo.queue(max_size=10).launch(
        server_name=os.getenv("HOST", "127.0.0.1"), max_file_size="100mb")
