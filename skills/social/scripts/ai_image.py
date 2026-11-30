#!/usr/bin/env python3
"""
ai_image.py: makes one image with the buyer's own image-generation account.

    python3 ai_image.py --prompt "..." --out yeez-work/pins/<today>/ai/<id>.jpg [--aspect 2:3] [--key yeez-work/image-key.json]

The key file is the buyer's own, saved once during setup:
    {"provider": "openai", "api_key": "sk-...", "model": "gpt-image-1"}
    {"provider": "gemini", "api_key": "AIza...", "model": "imagen-4.0-generate-001"}
"model" is optional. Nothing goes through yeez.ai: the image is made by the buyer's account and saved on their computer.
Prints the saved path, or "NO IMAGE KEY" / "IMAGE FAILED: <reason>" and exits 1.
"""
import argparse, base64, json, os, sys, urllib.request, urllib.error

SIZES = {"openai": {"2:3": "1024x1536", "1:1": "1024x1024", "3:2": "1536x1024", "4:5": "1024x1536", "9:16": "1024x1536"},
         "gemini": {"2:3": "3:4", "1:1": "1:1", "3:2": "4:3", "4:5": "3:4", "9:16": "9:16"}}


def post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def openai_image(key, prompt, aspect, model):
    j = post("https://api.openai.com/v1/images/generations",
             {"model": model or "gpt-image-1", "prompt": prompt, "size": SIZES["openai"].get(aspect, "1024x1536"), "n": 1},
             {"Authorization": "Bearer " + key})
    d = j["data"][0]
    if d.get("b64_json"):
        return base64.b64decode(d["b64_json"])
    return urllib.request.urlopen(d["url"], timeout=120).read()


def gemini_image(key, prompt, aspect, model):
    m = model or "imagen-4.0-generate-001"
    j = post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:predict",
             {"instances": [{"prompt": prompt}], "parameters": {"sampleCount": 1, "aspectRatio": SIZES["gemini"].get(aspect, "3:4")}},
             {"x-goog-api-key": key})
    return base64.b64decode(j["predictions"][0]["bytesBase64Encoded"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--aspect", default="2:3")
    ap.add_argument("--key", default=os.path.join("yeez-work", "image-key.json"))
    a = ap.parse_args()
    if not os.path.exists(a.key):
        print("NO IMAGE KEY"); sys.exit(1)
    k = json.load(open(a.key))
    prov = (k.get("provider") or "").lower()
    try:
        if prov == "openai":
            data = openai_image(k["api_key"], a.prompt, a.aspect, k.get("model"))
        elif prov == "gemini":
            data = gemini_image(k["api_key"], a.prompt, a.aspect, k.get("model"))
        else:
            print("IMAGE FAILED: provider must be openai or gemini"); sys.exit(1)
    except urllib.error.HTTPError as e:
        print("IMAGE FAILED:", e.code, e.read()[:300].decode("utf-8", "replace")); sys.exit(1)
    except Exception as e:
        print("IMAGE FAILED:", e); sys.exit(1)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    try:
        from PIL import Image
        import io
        Image.open(io.BytesIO(data)).convert("RGB").save(a.out, quality=92)
    except Exception:
        open(a.out, "wb").write(data)
    print(a.out)


if __name__ == "__main__":
    main()
