"""MediaPipe-kasvopisteistä mitat, samat pojalle, maalauksille ja oikeille lapsille. Asento poistetaan pään matriisilla. mittaa.py kuvat... -> json"""
import sys, json, pathlib, numpy as np, cv2
J = pathlib.Path(r"F:/code/Sibelius-Kullervo"); _L = None


def tunnista(f, raja=None, suurenna=None):
    global _L
    import mediapipe as mp
    from mediapipe.tasks.python import vision as V, BaseOptions as B
    if _L is None: _L = V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=B(model_asset_path=str(J / "build/osa2/mocap/face_landmarker.task")), output_face_blendshapes=True, output_facial_transformation_matrixes=True, num_faces=4, min_face_detection_confidence=.15, min_face_presence_confidence=.15))
    a = cv2.imread(str(f)) if isinstance(f, (str, pathlib.Path)) else f; h, w = a.shape[:2]; x0 = y0 = 0
    if raja: x0, y0, x1, y1 = int(raja[0] * w), int(raja[1] * h), int(raja[2] * w), int(raja[3] * h); a = a[y0:y1, x0:x1]
    k = max(1.0, 700 / max(a.shape[:2])); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC) if k > 1 else a; r = _L.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(a[..., ::-1])))
    if not r.face_landmarks: return None
    H, W = a.shape[:2]; P = [np.array([[q.x * W, q.y * H, q.z * W] for q in l]) for l in r.face_landmarks]; i = int(np.argmax([np.ptp(p[:, 0]) for p in P])); return P[i], {c.category_name: c.score for c in r.face_blendshapes[i]}, np.array(r.facial_transformation_matrixes[i]), a


def kulmat(M): R = M[:3, :3]; R = R / np.linalg.norm(R, axis=0); return [np.degrees(np.arcsin(np.clip(-R[1, 2], -1, 1))), np.degrees(np.arctan2(R[0, 2], R[2, 2])), np.degrees(np.arctan2(R[1, 0], R[1, 1]))]


def suorista(P, M):
    """Pisteet edestä: pään kierto pois (MediaPipen matriisi: y ylös, z kohti)."""
    R = M[:3, :3]; R = R / np.linalg.norm(R, axis=0); X = P * [1, -1, -1]; X = (X - X.mean(0)) @ R; return X * [1, -1, -1]


def mitat(P):
    d = lambda a, b: np.hypot(*(P[a] - P[b])[:2]); y = lambda *i: np.mean([P[k][1] for k in i]); x = lambda *i: np.mean([P[k][0] for k in i]); W = d(234, 454); ks = lambda a, b: (a + b) / 2
    ew = ks(d(33, 133), d(362, 263)); eh = ks(np.mean([d(159, 145), d(158, 153), d(160, 144)]), np.mean([d(386, 374), d(385, 380), d(387, 373)])); ir = ks(np.mean([d(469, 471), d(470, 472)]), np.mean([d(474, 476), d(475, 477)]))
    sy = y(33, 133, 362, 263); sisa, ulko = y(107, 55, 336, 285), y(70, 46, 300, 276); huip = y(105, 334, 52, 282)
    ca = lambda o, i: np.degrees(np.arctan2(-(P[i][1] - P[o][1]), abs(P[i][0] - P[o][0]))); H = y(152) - y(10); sl = y(168)
    keski = np.array([[a, b] for a, b in ((33, 263), (133, 362), (159, 386), (145, 374), (105, 334), (107, 336), (70, 300), (61, 291), (98, 327), (172, 397), (50, 280))]); mx = x(168, 6, 197, 195, 5, 4, 0, 17, 152); asy = np.mean([np.hypot((P[a][0] - mx) + (P[b][0] - mx), P[a][1] - P[b][1]) for a, b in keski]) / W
    return dict(silma_lev=ew / W, silma_kork=eh / W, aukiolo=eh / ew, iiris_lev=ir / W, iiris_nakyva=eh / ir, silmien_vali=d(133, 362) / W, silma_alhaalta=(y(152) - sy) / H, kulma_kork=(sy - ks(sisa, ulko)) / W, kulma_sisa=(sy - sisa) / W, kulma_ulko=(sy - ulko) / W, kulma_huippu=(sy - huip) / W,
                kulma_kallistus=ks(ca(70, 107), ca(300, 336)), silma_kallistus=-ks(ca(33, 133), ca(263, 362)), nena_pit=(y(2) - sl) / H, nena_lev=d(129, 358) / W, suu_lev=d(61, 291) / W, huulet=(y(17) - y(0)) / W, suupielet=(y(13, 14) - y(61, 291)) / d(61, 291) * 100, leuka=(y(152) - y(17)) / H, alakasvo=(y(152) - y(2)) / H, leuan_lev=d(172, 397) / W, posken_lev=d(136, 365) / W, kasvo_lk=W / H, epasym=asy * 100)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        r = tunnista(f); print(f, None if r is None else ({k: round(float(v), 3) for k, v in mitat(suorista(r[0], r[2])).items()}, np.round(kulmat(r[2]), 1)))
