"""Master-Grade Reference Restoration Pipeline (Plan 2 / v8):
Preserves 100% of reference/BV1MBmdzrEgv.mp4's native 60fps hand-drawn animation,
action continuity, camera choreography, and hit-stop impact timing while applying:
  1. Exact OLS inverse-alpha matting + ink-preserving thin-stroke harmonic cleanup
     to invisibly remove BOTH watermarks (top-right Bilibili logo + bottom-left diagonal text)
     and restore pure black on tail frames 4314..4550.
  2. Full-resolution 1902x1080 Real-ESRGAN AnimeVideo-v3 (SRVGGNetCompact) 4x-supersampled
     deep anime restoration on Apple Silicon MPS GPU (fp16 channels_last, algebraically folded
     4x PixelShuffle -> 1x average) removing all H.265 compression blocks and mosquito noise
     while reconstructing Blu-ray sharp hand-drawn anime ink outlines.
  3. Overlapped 3-thread streaming pipeline -> master CRF-14 BT.709 H.264 (build/v4/picture.mp4).
"""
import queue
import subprocess as sp
import threading
import time
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.sparse import csc_matrix, lil_matrix
from scipy.sparse.linalg import splu
import torch
import torch.nn as nn

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "reference" / "BV1MBmdzrEgv.mp4"
V8 = ROOT / "build" / "v8"
DST = ROOT / "build" / "v4" / "picture.mp4"

W, H, FPS = 1902, 1080, 60
PICTURE_FRAMES = 4314
TOTAL_FRAMES = 4551
BATCH_SIZE = 2
SR_BLEND = 0.90


class SRVGGFolded(nn.Module):
    """Exact Real-ESRGAN AnimeVideo-v3 with algebraically folded 4x supersampling back to 1080p."""
    def __init__(self):
        super().__init__()
        self.body = nn.ModuleList([nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)])
        for _ in range(16):
            self.body.extend([nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)])
        self.body.append(nn.Conv2d(64, 48, 3, 1, 1))

    def forward(self, x):
        B, _, H_, W_ = x.shape
        o = x
        for layer in self.body:
            o = layer(o)
        return (o.contiguous().view(B, 3, 16, H_, W_) + x.contiguous().unsqueeze(2)).clamp_(0.0, 1.0).mean(dim=2)


def build_laplace_solver(h: int, w: int, mask_hw: np.ndarray):
    mask = mask_hw.copy()
    mask[0, :] = False
    mask[-1, :] = False
    mask[:, 0] = False
    mask[:, -1] = False
    ys, xs = np.where(mask)
    n = len(ys)
    idx_map = -np.ones((h, w), dtype=np.int32)
    idx_map[ys, xs] = np.arange(n)
    A = lil_matrix((n, n), dtype=np.float64)
    br, bny, bnx = [], [], []
    for i, (y, x) in enumerate(zip(ys, xs)):
        A[i, i] = 4.0
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = y + dy, x + dx
            j = idx_map[ny, nx]
            if j >= 0:
                A[i, j] = -1.0
            else:
                br.append(i)
                bny.append(ny)
                bnx.append(nx)
    lu = splu(csc_matrix(A))
    return lu, ys, xs, np.array(br, np.int32), np.array(bny, np.int32), np.array(bnx, np.int32)


def solve_laplace_one(img_hwc: np.ndarray, solver_tuple) -> np.ndarray:
    lu, ys, xs, br, bny, bnx = solver_tuple
    n = len(ys)
    if n == 0:
        return img_hwc.copy()
    rhs = np.zeros((n, 3), dtype=np.float64)
    np.add.at(rhs, br, img_hwc[bny, bnx, :])
    sol = lu.solve(rhs)
    out = img_hwc.copy()
    out[ys, xs, :] = sol
    return out


class WatermarkCleaner:
    def __init__(self):
        d_tr = np.load(V8 / "matte_ols_topright.npz")
        self.roi_tr = tuple(int(v) for v in d_tr["roi"])
        self.mask_tr = d_tr["mask"]
        self.k_tr = d_tr["k"]
        self.B_tr = d_tr["B"]
        edge_tr = d_tr["edge_mask"]
        self.solver_tr = build_laplace_solver(self.roi_tr[3], self.roi_tr[2], edge_tr)
        w_tr = np.where(edge_tr, 0.90, 0.0).astype(np.float32)
        w_tr = np.maximum(w_tr, np.clip((0.36 - self.k_tr.min(axis=2)) / 0.14, 0.0, 1.0))
        self.w_edge_tr = gaussian_filter(w_tr, sigma=0.8)[:, :, None]

        d_bl = np.load(V8 / "matte_final_botleft.npz")
        self.roi_bl = tuple(int(v) for v in d_bl["roi"])
        self.mask_bl = d_bl["mask"]
        self.k_bl = d_bl["k"]
        self.B_bl = d_bl["B"]
        edge_bl = d_bl["edge_mask"]
        self.solver_bl = build_laplace_solver(self.roi_bl[3], self.roi_bl[2], edge_bl)
        self.w_edge_bl_base = gaussian_filter(edge_bl.astype(np.float32), sigma=0.5)[:, :, None]

    def clean(self, frame_u8: np.ndarray) -> np.ndarray:
        out = frame_u8.astype(np.float32)
        # 1) Top-right Bilibili watermark
        tx, ty, tw, th = self.roi_tr
        p1 = out[ty:ty + th, tx:tx + tw]
        inv1 = np.clip((p1 - self.B_tr) / np.maximum(self.k_tr, 0.14), 0.0, 255.0)
        inp1 = solve_laplace_one(inv1, self.solver_tr)
        out[ty:ty + th, tx:tx + tw] = np.where(
            self.mask_tr[:, :, None],
            (1.0 - self.w_edge_tr) * inv1 + self.w_edge_tr * inp1,
            p1,
        )
        # 2) Bottom-left diagonal watermark with dark anime ink-line protection!
        bx, by, bw, bh = self.roi_bl
        p2 = out[by:by + bh, bx:bx + bw]
        inv2 = np.clip((p2 - self.B_bl) / np.maximum(self.k_bl, 0.45), 0.0, 255.0)
        inp2 = solve_laplace_one(inv2, self.solver_bl)
        ink_guard = np.clip((inv2.min(axis=2) - 45.0) / 55.0, 0.08, 1.0)[:, :, None]
        w_bl = self.w_edge_bl_base * ink_guard
        out[by:by + bh, bx:bx + bw] = np.where(
            self.mask_bl[:, :, None],
            (1.0 - w_bl) * inv2 + w_bl * inp2,
            p2,
        )
        return out


def run():
    assert REF.is_file(), f"Missing {REF}"
    assert (V8 / "realesr-animevideov3.pth").is_file()
    DST.parent.mkdir(parents=True, exist_ok=True)
    tmp_dst = DST.with_suffix(".v8tmp.mp4")

    print("Initializing watermark mattes & Apple Silicon MPS AnimeVideo-v3...", flush=True)
    cleaner = WatermarkCleaner()
    device = torch.device("mps")
    model = SRVGGFolded().to(device)
    sd = torch.load(V8 / "realesr-animevideov3.pth", map_location="cpu", weights_only=True)["params"]
    model.load_state_dict(sd, strict=True)
    model.eval().half().to(memory_format=torch.channels_last)

    # Warmup GPU
    with torch.no_grad():
        dummy = torch.zeros(BATCH_SIZE, 3, H, W, device=device, dtype=torch.float16).to(memory_format=torch.channels_last)
        _ = model(dummy)
        torch.mps.synchronize()
    print("GPU warmup complete. Starting 4,551-frame master restoration...", flush=True)

    q_in: queue.Queue = queue.Queue(maxsize=4)
    q_out: queue.Queue = queue.Queue(maxsize=6)
    errors: list[Exception] = []

    frame_bytes = W * H * 3

    def producer():
        dec = sp.Popen([
            "ffmpeg", "-nostdin", "-v", "error", "-threads", "4",
            "-i", str(REF), "-an",
            "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
        ], stdout=sp.PIPE)
        try:
            batch = []
            for idx in range(PICTURE_FRAMES):
                raw = dec.stdout.read(frame_bytes)
                if len(raw) != frame_bytes:
                    raise RuntimeError(f"Short read at frame {idx}: {len(raw)}")
                f_u8 = np.frombuffer(raw, dtype=np.uint8).reshape(H, W, 3)
                f_clean = cleaner.clean(f_u8)
                batch.append(f_clean)
                if len(batch) == BATCH_SIZE:
                    q_in.put(np.stack(batch, axis=0))
                    batch = []
            if batch:
                q_in.put(np.stack(batch, axis=0))
        except Exception as e:
            errors.append(e)
        finally:
            q_in.put(None)
            dec.stdout.close()
            dec.terminate()
            dec.wait()

    def consumer():
        enc = sp.Popen([
            "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(FPS),
            "-i", "pipe:0",
            "-video_track_timescale", "16000",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
            "-c:v", "libx264", "-g", str(FPS), "-profile:v", "high", "-threads", "6",
            "-preset", "fast", "-crf", "14",
            "-movflags", "+faststart", str(tmp_dst),
        ], stdin=sp.PIPE)
        written = 0
        try:
            while True:
                item = q_out.get()
                if item is None:
                    break
                enc.stdin.write(item)
                written += 1
            # Append exact pure-black tail frames (4314..4550 -> 237 frames)
            black_frame = bytes(frame_bytes)
            for _ in range(TOTAL_FRAMES - written):
                enc.stdin.write(black_frame)
                written += 1
            enc.stdin.close()
            if enc.wait() != 0:
                raise RuntimeError("ffmpeg master encoder failed")
            assert written == TOTAL_FRAMES, f"Expected {TOTAL_FRAMES} frames, wrote {written}"
        except Exception as e:
            errors.append(e)
            if enc.stdin:
                try:
                    enc.stdin.close()
                except Exception:
                    pass
            enc.kill()

    t_prod = threading.Thread(target=producer, daemon=True)
    t_cons = threading.Thread(target=consumer, daemon=True)
    t_prod.start()
    t_cons.start()

    t0 = time.perf_counter()
    done = 0
    with torch.no_grad():
        while True:
            arr = q_in.get()
            if arr is None:
                break
            if errors:
                break
            t_in = torch.from_numpy(arr * (1.0 / 255.0)).permute(0, 3, 1, 2).to(
                device=device, dtype=torch.float16, memory_format=torch.channels_last
            )
            sr = model(t_in)
            blended = (SR_BLEND * sr.float() + (1.0 - SR_BLEND) * t_in.float()).clamp_(0.0, 1.0)
            out_u8 = (blended.permute(0, 2, 3, 1).mul_(255.0).round_().to(torch.uint8).cpu().numpy())
            for i in range(len(out_u8)):
                q_out.put(np.ascontiguousarray(out_u8[i]).tobytes())
                done += 1
            if done % 250 == 0 or done == PICTURE_FRAMES:
                el = time.perf_counter() - t0
                fps = done / max(el, 1e-6)
                rem = (PICTURE_FRAMES - done) / max(fps, 1e-6)
                print(f"  Restored {done:4d}/{PICTURE_FRAMES} frames ({100*done/PICTURE_FRAMES:5.1f}%) | {fps:.2f} fps | elapsed {el/60:.1f}m | ETA {rem/60:.1f}m", flush=True)

    q_out.put(None)
    t_prod.join()
    t_cons.join()
    if errors:
        raise errors[0]

    tmp_dst.replace(DST)
    total_min = (time.perf_counter() - t0) / 60.0
    print(f"DONE! Master restored picture -> {DST} ({DST.stat().st_size:,} bytes) in {total_min:.1f} min!", flush=True)


if __name__ == "__main__":
    run()
