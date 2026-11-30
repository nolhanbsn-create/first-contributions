# -*- coding: utf-8 -*-
"""Appels fal.ai : clé depuis .env, upload, appel avec 1 nouvel essai, téléchargement."""
import hashlib
import os
import sys
import time
import urllib.request

from . import utils

_ready = False


def init():
    global _ready
    if _ready:
        return
    try:
        from dotenv import load_dotenv
    except ImportError:
        sys.exit("❌ Installe les dépendances : pip install -r requirements.txt")
    load_dotenv(os.path.join(utils.ROOT, ".env"))
    if not os.environ.get("FAL_KEY"):
        sys.exit("❌ FAL_KEY absente. Crée le fichier .env (voir .env.example) avec : FAL_KEY=ta_cle")
    _ready = True


def _client():
    init()
    import fal_client
    return fal_client


def upload(path):
    """Upload un fichier local (avec cache par empreinte pour ne pas ré-uploader)."""
    full = os.path.join(utils.ROOT, path)
    with open(full, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()[:16]
    state = utils.load_state()
    cache = state.setdefault("uploads", {})
    if digest in cache:
        return cache[digest]
    try:
        url = _client().upload_file(full)
    except Exception as exc:  # noqa: BLE001 — hôte d'upload inaccessible : envoi en ligne
        if not full.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            raise
        print("    (upload impossible : %s → image envoyée en ligne)" % str(exc)[:80])
        return _data_uri(full)
    cache[digest] = url
    utils.save_state(state)
    return url


def _data_uri(full):
    """Image → data URI JPEG haute qualité (plus légère qu'un PNG 2K)."""
    import base64
    import io
    from PIL import Image
    im = Image.open(full).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=93)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def call(endpoint, arguments, label):
    """Appelle un modèle. En cas d'échec : 1 nouvel essai, puis None (+ erreur notée)."""
    fal = _client()

    def on_update(update):
        if isinstance(update, fal.InProgress) and update.logs:
            for log in update.logs:
                msg = log.get("message", "").strip()
                if msg:
                    print("    · %s" % msg[:120])

    for attempt in (1, 2):
        try:
            print("  → %s [%s] (essai %d)…" % (label, endpoint, attempt))
            t0 = time.time()
            result = fal.subscribe(endpoint, arguments=arguments, with_logs=True,
                                   on_queue_update=on_update)
            print("    ✓ terminé en %.0f s" % (time.time() - t0))
            return result
        except Exception as exc:  # noqa: BLE001
            print("    ✗ échec : %s" % exc)
            if attempt == 2:
                utils.log_error("%s (%s) : %s" % (label, endpoint, exc))
                return None
            time.sleep(5)


def download(url, dest):
    full = os.path.join(utils.ROOT, dest)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    tmp = full + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": "kevin-pipeline/1.0"})
    with urllib.request.urlopen(req, timeout=600) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    os.replace(tmp, full)
    return dest


def first_url(result, kind):
    """Extrait l'URL du média d'une réponse fal (video / images / audio / image)."""
    if not result:
        return None
    if kind == "video":
        v = result.get("video")
        return v.get("url") if isinstance(v, dict) else v
    if kind == "images":
        imgs = result.get("images") or ([result["image"]] if result.get("image") else [])
        return [i["url"] if isinstance(i, dict) else i for i in imgs]
    if kind == "audio":
        a = result.get("audio") or result.get("audio_file")
        return a.get("url") if isinstance(a, dict) else a
    raise ValueError(kind)
