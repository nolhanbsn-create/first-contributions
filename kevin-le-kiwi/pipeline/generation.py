# -*- coding: utf-8 -*-
"""Étapes 1 et 2 : image de référence, keyframes, clips vidéo."""
import concurrent.futures as cf
import os
import random
import shutil

import config
from . import fal_api, utils

MAX_PARALLEL = 4


# =================================================================== ÉTAPE 1
def ref_paths():
    return [utils.p(config.DIRS["ref"], "ref_%d.png" % i) for i in range(1, config.REF_VARIANTS + 1)]


def chosen_ref():
    ref = utils.load_state().get("ref")
    return ref if ref and utils.exists(ref) else None


def choose_ref(number=None):
    paths = [r for r in ref_paths() if utils.exists(r)]
    if not paths:
        print("Aucune image de référence dans ./ref/. Lance : python generate.py --step ref")
        return None
    if number is None:
        print("\nImages de référence disponibles :")
        for i, r in enumerate(paths, 1):
            print("  %d) %s" % (i, r))
        number = utils.ask_choice("Quelle image garder ?", [str(i) for i in range(1, len(paths) + 1)])
        if number is None:
            print("Choix reporté. Plus tard : python generate.py --ref N")
            return None
    ref = paths[int(number) - 1]
    shutil.copyfile(os.path.join(utils.ROOT, ref), os.path.join(utils.ROOT, config.DIRS["ref"], "reference.png"))
    state = utils.load_state()
    state["ref"] = ref
    utils.save_state(state)
    print("✓ Référence retenue : %s (copiée dans ref/reference.png)" % ref)
    return ref


def step_ref():
    utils.d("ref")
    existing = [r for r in ref_paths() if utils.exists(r)]
    if existing:
        print("Des images de référence existent déjà : %s" % ", ".join(existing))
        if not utils.ask("En générer 4 nouvelles ? (les anciennes seront archivées)"):
            if not chosen_ref():
                choose_ref()
            return
    m = config.IMAGE_MODELS[config.IMAGE_MODEL]
    n = config.REF_VARIANTS
    if not utils.confirm_cost([("Image de référence (%s)" % m["endpoint"], n,
                                "%.3f $/img" % m["price_per_image"], n * m["price_per_image"])]):
        print("Annulé.")
        return
    for r in existing:
        utils.archive(r)

    urls = []
    per_call = max(1, m.get("max_images_per_call", 1))
    remaining = n
    while remaining > 0:
        k = min(per_call, remaining)
        args = dict(m["args"], prompt=config.REF_PROMPT, num_images=k)
        res = fal_api.call(m["endpoint"], args, "référence")
        got = fal_api.first_url(res, "images") or []
        urls += got
        remaining -= k
        if not got:
            break
    for i, url in enumerate(urls[:n], 1):
        fal_api.download(url, ref_paths()[i - 1])
        print("  ✓ %s" % ref_paths()[i - 1])
    if not urls:
        print("❌ Aucune image générée (voir logs/errors.log).")
        return
    print("\nOuvre les images dans ./ref/ et choisis.")
    choose_ref()


# =================================================================== KEYFRAMES
def keyframe_path(shot_id):
    return utils.p(config.DIRS["keyframes"], "plan_%s.png" % shot_id)


def gen_keyframe(s, ref_url):
    m = config.KEYFRAME_MODEL
    args = dict(m["args"])
    args["prompt"] = config.KEYFRAME_PREFIX + s["keyframe"]
    args[m["image_list_param"]] = [ref_url]
    res = fal_api.call(m["endpoint"], args, "keyframe plan %s" % s["id"])
    urls = fal_api.first_url(res, "images")
    if not urls:
        return None
    return fal_api.download(urls[0], keyframe_path(s["id"]))


# =================================================================== ÉTAPE 2
def gen_seconds(s):
    m = config.VIDEO_MODELS[config.VIDEO_MODEL]
    want = s.get("gen_duration") or s["duration"]
    ok = [x for x in m["durations"] if x >= want]
    return min(ok) if ok else max(m["durations"])


def video_price(s):
    m = config.VIDEO_MODELS[config.VIDEO_MODEL]
    audio = s.get("audio", True)
    pps = m["price_per_second_audio"] if audio else m["price_per_second_no_audio"]
    return gen_seconds(s) * pps


def variant_path(shot_id, v):
    return utils.p(config.DIRS["variants"], "plan_%s_v%d.mp4" % (shot_id, v))


def gen_video(s, image_url, variant):
    m = config.VIDEO_MODELS[config.VIDEO_MODEL]
    args = dict(m["args"])
    args["prompt"] = config.VIDEO_PREFIX + " " + s["prompt"]
    args[m["image_param"]] = image_url
    args["duration"] = m["duration_format"].format(gen_seconds(s))
    if m.get("audio_param"):
        args[m["audio_param"]] = bool(s.get("audio", True))
    if m.get("supports_negative_prompt") and config.VIDEO_NEGATIVE_PROMPT:
        args["negative_prompt"] = config.VIDEO_NEGATIVE_PROMPT
    if m.get("supports_seed"):
        args["seed"] = random.randint(1, 2 ** 31 - 1)
    res = fal_api.call(m["endpoint"], args, "plan %s v%d" % (s["id"], variant))
    url = fal_api.first_url(res, "video")
    if not url:
        return None
    dest = variant_path(s["id"], variant)
    if utils.exists(dest):
        utils.archive(dest)
    return fal_api.download(url, dest)


def choose_variant(shot_id, number=None):
    variants = sorted(f for f in os.listdir(os.path.join(utils.ROOT, utils.d("variants")))
                      if f.startswith("plan_%s_v" % shot_id) and f.endswith(".mp4"))
    if not variants:
        print("Aucune variante pour le plan %s." % shot_id)
        return None
    nums = [f[len("plan_%s_v" % shot_id):-4] for f in variants]
    if number is None:
        print("\nPlan %s – variantes :" % shot_id)
        for f in variants:
            print("  %s" % utils.p(config.DIRS["variants"], f))
        number = utils.ask_choice("Quelle variante garder pour le plan %s ?" % shot_id, nums)
        if number is None:
            print("  Choix reporté : python generate.py --choose %s=N" % shot_id)
            return None
    src = variant_path(shot_id, int(number))
    dest = utils.clip_path(shot_id)
    if utils.exists(dest):
        if not utils.ask("%s existe déjà. Le remplacer par la variante %s ? (l'ancien est archivé)"
                         % (dest, number)):
            return None
        utils.archive(dest)
    shutil.copyfile(os.path.join(utils.ROOT, src), os.path.join(utils.ROOT, dest))
    state = utils.load_state()
    state.setdefault("variant_choice", {})[shot_id] = int(number)
    utils.save_state(state)
    print("  ✓ %s ← %s" % (dest, src))
    return dest


def step_clips(shot_ids, explicit, new_keyframes=False):
    """explicit=True quand --plan est donné : on propose de remplacer les clips existants."""
    utils.d("clips"), utils.d("variants"), utils.d("keyframes")
    ref = chosen_ref()
    if not ref:
        print("❌ Choisis d'abord l'image de référence (python generate.py --step ref).")
        return
    vm = config.VIDEO_MODELS[config.VIDEO_MODEL]
    km = config.KEYFRAME_MODEL

    # ---- quels plans générer ?
    todo = []
    for sid in shot_ids:
        s = utils.shot(sid)
        dest = utils.clip_path(sid)
        if utils.exists(dest):
            if not explicit:
                print("  · plan %s : %s existe déjà → conservé" % (sid, dest))
                continue
            if not utils.ask("Le clip %s existe déjà. Le regénérer ? (l'ancien sera archivé, jamais supprimé)" % dest):
                print("  · plan %s conservé." % sid)
                continue
        todo.append(s)
    if not todo:
        print("Rien à générer.")
        return

    need_kf = []
    if config.KEYFRAME_MODE == "edit":
        for s in todo:
            if not utils.exists(keyframe_path(s["id"])):
                need_kf.append(s)
            elif new_keyframes or (explicit and utils.ask(
                    "Garder la keyframe existante %s pour le plan %s ? (non = en refaire une)"
                    % (keyframe_path(s["id"]), s["id"]), default=True) is False):
                need_kf.append(s)

    # ---- estimation
    lines = []
    if need_kf:
        lines.append(("Keyframes (%s)" % km["endpoint"], len(need_kf), "%.3f $/img" % km["price_per_image"],
                      len(need_kf) * km["price_per_image"]))
    for s in todo:
        n = config.KEY_PLAN_VARIANTS if utils.is_key_shot(s) else 1
        unit = video_price(s)
        lines.append(("Plan %s – %ds%s%s" % (s["id"], gen_seconds(s), "" if s.get("audio", True) else " sans audio",
                                             " (variantes)" if n > 1 else ""),
                      n, "%.2f $" % unit, n * unit))
    print("\nModèle vidéo : %s" % vm["endpoint"])
    for s in todo:
        if gen_seconds(s) < s["duration"]:
            print("  ⚠ plan %s : %ds demandées mais le modèle est limité à %ds (le dernier plan sera figé au montage)"
                  % (s["id"], s["duration"], gen_seconds(s)))
    if not utils.confirm_cost(lines):
        print("Annulé.")
        return

    errors = []
    # ---- keyframes
    if config.KEYFRAME_MODE == "edit":
        ref_url = fal_api.upload(ref)
        if need_kf:
            print("\n— Keyframes —")
            for s in need_kf:
                if utils.exists(keyframe_path(s["id"])):
                    utils.archive(keyframe_path(s["id"]))
            with cf.ThreadPoolExecutor(MAX_PARALLEL) as ex:
                futs = {ex.submit(gen_keyframe, s, ref_url): s for s in need_kf}
                for f in cf.as_completed(futs):
                    s = futs[f]
                    if f.result():
                        print("  ✓ keyframe plan %s" % s["id"])
                    else:
                        errors.append("keyframe plan %s" % s["id"])
            if config.KEYFRAME_REVIEW and need_kf:
                print("\nRegarde les keyframes dans ./keyframes/ (1re image de chaque plan).")
                print("Tu peux modifier un prompt \"keyframe\" dans config.py et relancer avec --plan N --new-keyframe.")
                if not utils.ask("Continuer vers la génération vidéo ?", default=True):
                    return

    # ---- vidéos
    print("\n— Vidéos —")
    jobs = []
    for s in todo:
        if config.KEYFRAME_MODE == "edit":
            kf = keyframe_path(s["id"])
            if not utils.exists(kf):
                errors.append("plan %s : pas de keyframe, vidéo non générée" % s["id"])
                continue
            img = kf
        else:
            img = ref
        n = config.KEY_PLAN_VARIANTS if utils.is_key_shot(s) else 1
        for v in range(1, n + 1):
            jobs.append((s, img, v))
    images = {img: fal_api.upload(img) for _, img, _ in jobs}
    results = {}
    with cf.ThreadPoolExecutor(MAX_PARALLEL) as ex:
        futs = {ex.submit(gen_video, s, images[img], v): (s, v) for s, img, v in jobs}
        for f in cf.as_completed(futs):
            s, v = futs[f]
            try:
                out = f.result()
            except Exception as exc:  # noqa: BLE001 (ex. téléchargement)
                utils.log_error("plan %s v%d : %s" % (s["id"], v, exc))
                out = None
            results.setdefault(s["id"], []).append(out)
            if not out:
                errors.append("plan %s variante %d" % (s["id"], v))

    # ---- placement / choix des variantes
    for s in todo:
        ok = [r for r in results.get(s["id"], []) if r]
        if not ok:
            continue
        if len(ok) == 1 and not utils.is_key_shot(s):
            dest = utils.clip_path(s["id"])
            if utils.exists(dest):
                utils.archive(dest)
            shutil.move(os.path.join(utils.ROOT, ok[0]), os.path.join(utils.ROOT, dest))
            print("  ✓ %s" % dest)
        else:
            choose_variant(s["id"])

    print()
    if errors:
        print("⚠ Échecs (détails dans logs/errors.log) :")
        for e in errors:
            print("   - %s" % e)
        print("  Relance-les avec : python generate.py --plan N")
    else:
        print("✓ Tous les plans demandés ont été générés.")
