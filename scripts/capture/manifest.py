"""Writes <out>/manifest.json for a capture run: python3 manifest.py <scenes.json> <scene ids> <out dir>.

The contract is the one superagent's marketing_capture reads (googleFi-monitor docs/capture.md): every
requested scene appears once, with the files that exist; unknown scenes and scenes without results fail.
"""
import datetime
import json
import os
import sys


def main(scenes_path: str, ids: str, out: str, script_path: str = "") -> int:
    with open(scenes_path) as f:
        listed = {s["id"]: s for s in json.load(f)["scenes"]}
    if script_path:
        with open(script_path) as f:
            # inline scenes (superagent's marketing_capture) are Xcode scenes only
            listed.update({s["id"]: s for s in json.load(f)["scenes"] if str(s.get("id", "")).startswith("xcode/")})
    results = {}
    path = os.path.join(out, "xcode", "results.json")
    if os.path.exists(path):
        with open(path) as f:
            results = {r["id"]: r for r in json.load(f)}
    env = os.environ
    server, repo, run = env.get("GITHUB_SERVER_URL"), env.get("GITHUB_REPOSITORY"), env.get("GITHUB_RUN_ID")
    scenes = []
    for sid in dict.fromkeys(i.strip() for i in ids.split(",") if i.strip()):
        scene, got = listed.get(sid), results.get(sid)
        entry = {"id": sid, "platform": sid.split("/")[0], "kind": scene and scene.get("kind"),
                 "title": scene and scene.get("title"), "status": "failed", "files": []}
        if scene is None:
            entry["error"] = "unknown scene"
        elif got is None:
            entry["error"] = "no result"
        else:
            entry["files"] = [p for p in got["files"] if os.path.isfile(os.path.join(out, p))]
            entry["status"] = got["status"]
            if got.get("error"):
                entry["error"] = got["error"]
        scenes.append(entry)
    manifest = {"version": 1, "repo": repo, "ref": env.get("GITHUB_HEAD_REF") or env.get("GITHUB_REF_NAME"),
                "commit": env.get("GITHUB_SHA"), "run_id": int(run) if run else None,
                "run_url": f"{server}/{repo}/actions/runs/{run}" if run else None,
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds"),
                "scenes": scenes}
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
