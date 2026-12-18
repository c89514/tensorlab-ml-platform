"""Generate original 720p Vietnamese animated ML explainer videos for TensorLab.

Inspired by the teaching cadence of Hoc AI Cung Tai! (@learningAI-v5h):
1. tensorlab_gradient_descent.mp4 (approx. 72s, 5 animated scenes, Khóa 1 · Bài 1.3)
2. tensorlab_linear_regression.mp4 (approx. 52s, 4 animated scenes, Khóa 2 · Bài 2.1)
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path
from typing import Callable

import imageio_ffmpeg
import matplotlib
import numpy as np
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402

plt.rcParams["mathtext.fontset"] = "stix"
plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]

WIDTH = 1280
HEIGHT = 720
FPS = 12

ROOT_DIR = Path(__file__).resolve().parent.parent
VIDEOS_DIR = ROOT_DIR / "videos"
VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

# Palette: Archival Lab Paper & Ink + Signal Cobalt
BG_PAPER = (246, 247, 249)
CARD_WHITE = (255, 255, 255)
BORDER_SLATE = (226, 232, 240)
INK_DARK = (15, 23, 42)
INK_MUTED = (71, 85, 105)
COBALT = (29, 78, 216)
COBALT_SOFT = (219, 234, 254)
EMERALD = (5, 150, 105)
EMERALD_SOFT = (209, 250, 229)
ROSE = (225, 29, 72)
CODE_BG = (14, 17, 23)


def _load_font(filename: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path("C:/Windows/Fonts") / filename,
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for p in candidates:
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


FONT_TITLE = _load_font("segoeuib.ttf", 35)
FONT_SUBTITLE_H = _load_font("segoeuib.ttf", 22)
FONT_BODY = _load_font("segoeui.ttf", 21)
FONT_BODY_B = _load_font("segoeuib.ttf", 21)
FONT_SMALL = _load_font("segoeui.ttf", 16)
FONT_SMALL_B = _load_font("segoeuib.ttf", 16)
FONT_CAPTION = _load_font("segoeui.ttf", 22)
FONT_CODE = _load_font("consola.ttf", 21)

_LATEX_CACHE: dict[tuple[str, int, str, str], Image.Image] = {}


def _render_latex(expr: str, fontsize: int = 32, color: str = "#1D4ED8", bg_hex: str = "#FFFFFF") -> Image.Image:
    """Render publication-grade LaTeX formula with STIX mathtext and crop tightly."""
    key = (expr, fontsize, color, bg_hex)
    if key in _LATEX_CACHE:
        return _LATEX_CACHE[key]

    fig = plt.figure(figsize=(10, 2.2), dpi=160)
    fig.patch.set_facecolor(bg_hex)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(bg_hex)
    ax.axis("off")
    ax.text(0.5, 0.5, expr, fontsize=fontsize, color=color, ha="center", va="center", fontweight="bold")
    canvas = FigureCanvasAgg(fig)
    canvas.draw()
    arr = np.asarray(canvas.buffer_rgba())[:, :, :3]
    plt.close(fig)

    bg_rgb = tuple(int(bg_hex.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    diff = np.abs(arr.astype(np.int16) - np.array(bg_rgb, dtype=np.int16)).sum(axis=2)
    ys, xs = np.where(diff > 14)
    im = Image.fromarray(arr, "RGB")
    if len(xs) > 0 and len(ys) > 0:
        pad = 10
        x0 = max(0, int(xs.min()) - pad)
        y0 = max(0, int(ys.min()) - pad)
        x1 = min(im.width, int(xs.max()) + pad + 1)
        y1 = min(im.height, int(ys.max()) + pad + 1)
        im = im.crop((x0, y0, x1, y1))
    _LATEX_CACHE[key] = im
    return im


def _ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _draw_chrome(
    img: Image.Image,
    badge: str,
    header_title: str,
    subtitle: str,
    global_progress: float,
) -> None:
    draw = ImageDraw.Draw(img, "RGBA")
    draw.rectangle([0, 0, WIDTH, 6], fill=(226, 232, 240, 255))
    draw.rectangle([0, 0, int(WIDTH * max(0.0, min(1.0, global_progress))), 6], fill=(29, 78, 216, 255))

    draw.rectangle([0, 6, WIDTH, 64], fill=(255, 255, 255, 255))
    draw.line([(0, 64), (WIDTH, 64)], fill=(226, 232, 240, 255), width=2)

    draw.rounded_rectangle([32, 16, 174, 52], radius=8, fill=(29, 78, 216, 255))
    draw.text((48, 22), "TensorLab", font=FONT_SMALL_B, fill=(255, 255, 255, 255))

    bw = draw.textbbox((0, 0), badge, font=FONT_SMALL_B)[2] + 24
    draw.rounded_rectangle([190, 18, 190 + bw, 50], radius=8, fill=(239, 246, 255, 255), outline=(191, 219, 254, 255))
    draw.text((202, 24), badge, font=FONT_SMALL_B, fill=COBALT)

    draw.text((210 + bw, 22), header_title, font=FONT_BODY_B, fill=INK_DARK)

    lines = _wrap_text(draw, subtitle, FONT_CAPTION, WIDTH - 140)
    bar_h = 26 + 32 * len(lines)
    top_y = HEIGHT - bar_h - 14
    draw.rounded_rectangle([40, top_y, WIDTH - 40, HEIGHT - 14], radius=12, fill=(15, 23, 42, 232))
    for i, ln in enumerate(lines):
        tw = draw.textbbox((0, 0), ln, font=FONT_CAPTION)[2]
        draw.text(((WIDTH - tw) // 2, top_y + 12 + i * 32), ln, font=FONT_CAPTION, fill=(248, 250, 252, 255))


def _fig_to_pil(fig: plt.Figure, px_w: int, px_h: int) -> Image.Image:
    canvas = FigureCanvasAgg(fig)
    canvas.draw()
    buf = np.asarray(canvas.buffer_rgba())
    im = Image.fromarray(buf, "RGBA").convert("RGB")
    if im.size != (px_w, px_h):
        im = im.resize((px_w, px_h), Image.Resampling.BILINEAR)
    plt.close(fig)
    return im


def _synthesize_scene_audio(text: str, out_wav: Path, tmp_dir: Path) -> float:
    raw_mp3 = tmp_dir / f"{out_wav.stem}_raw.mp3"
    tts = gTTS(text=text, lang="vi", slow=False)
    tts.save(str(raw_mp3))

    cmd = [
        FFMPEG_EXE,
        "-y",
        "-i",
        str(raw_mp3),
        "-filter:a",
        "atempo=1.16,apad=pad_dur=0.55",
        "-ar",
        "44100",
        "-ac",
        "2",
        str(out_wav),
    ]
    subprocess.run(cmd, check=True, capture_output=True)

    probe = subprocess.run([FFMPEG_EXE, "-i", str(out_wav)], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", probe.stderr)
    if not m:
        return 6.0
    h, mn, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return max(h * 3600 + mn * 60 + s, 3.0)


def _render_video(output_mp4: Path, scenes: list[dict]) -> None:
    with tempfile.TemporaryDirectory(prefix="tensorlab_vid_") as td:
        tmp_dir = Path(td)
        wav_files: list[Path] = []
        durations: list[float] = []

        for idx, sc in enumerate(scenes):
            wav = tmp_dir / f"scene_{idx}.wav"
            dur = _synthesize_scene_audio(sc["narration"], wav, tmp_dir)
            wav_files.append(wav)
            durations.append(dur)
            print(f"  Scene {idx + 1}/{len(scenes)} audio: {dur:.2f}s")

        concat_list = tmp_dir / "concat.txt"
        concat_list.write_text("\n".join(f"file '{w.as_posix()}'" for w in wav_files), encoding="utf-8")
        full_wav = tmp_dir / "full_audio.wav"
        subprocess.run(
            [FFMPEG_EXE, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(full_wav)],
            check=True,
            capture_output=True,
        )

        frame_counts = [max(int(round(d * FPS)), 24) for d in durations]
        total_frames = sum(frame_counts)

        ff_cmd = [
            FFMPEG_EXE,
            "-y",
            "-f",
            "rawvideo",
            "-vcodec",
            "rawvideo",
            "-s",
            f"{WIDTH}x{HEIGHT}",
            "-pix_fmt",
            "rgb24",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-i",
            str(full_wav),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "26",
            "-preset",
            "fast",
            "-movflags",
            "+faststart",
            "-c:a",
            "aac",
            "-b:a",
            "96k",
            "-shortest",
            str(output_mp4),
        ]
        proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None

        done = 0
        for sc, n_frames in zip(scenes, frame_counts):
            renderer: Callable[[float, float], Image.Image] = sc["render"]
            for f in range(n_frames):
                local_t = f / max(n_frames - 1, 1)
                global_t = (done + f) / max(total_frames - 1, 1)
                frame = renderer(local_t, global_t)
                if frame.mode != "RGB":
                    frame = frame.convert("RGB")
                proc.stdin.write(frame.tobytes())
            done += n_frames

        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed ({rc}): {stderr[-1200:]}")
        size_kb = output_mp4.stat().st_size / 1024
        print(f"Created {output_mp4.name}: {total_frames / FPS:.1f}s, {size_kb:.0f} KB")


# ==============================================================================
# VIDEO 1: GRADIENT DESCENT & LEARNING RATE (Khóa 1 · Bài 1.3)
# ==============================================================================
def build_gradient_descent_video() -> None:
    print("Rendering Video 1: Gradient Descent...")
    formula_gd_img = _render_latex(r"$\theta_{t+1} = \theta_t - \eta \cdot \nabla L(\theta_t)$", fontsize=22, color="#1D4ED8", bg_hex="#FFFFFF")
    scene3_cache: dict[int, Image.Image] = {}
    scene4_cache: dict[int, Image.Image] = {}
    scene5_cache: dict[int, Image.Image] = {}

    def scene1(t: float, g: float) -> Image.Image:
        img = Image.new("RGB", (WIDTH, HEIGHT), BG_PAPER)
        draw = ImageDraw.Draw(img, "RGBA")

        draw.rounded_rectangle([48, 92, 690, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
        draw.rounded_rectangle([80, 126, 355, 162], radius=8, fill=COBALT_SOFT)
        draw.text((96, 134), "KHÓA 1 · BÀI 1.3", font=FONT_SMALL_B, fill=COBALT)

        draw.text((80, 186), "Thuật toán Gradient Descent", font=FONT_TITLE, fill=INK_DARK)
        draw.text((80, 236), "Tối ưu hóa mô hình Học máy từng bước", font=FONT_SUBTITLE_H, fill=COBALT)

        bullets = [
            "1. Hàm mất mát Loss đo sai số dự đoán của mô hình.",
            "2. Đạo hàm cho biết độ dốc tại vị trí hiện tại.",
            "3. Đi ngược hướng dốc để tiến về đáy thung lũng.",
            "4. Tốc độ học η quyết định độ lớn mỗi bước đi.",
        ]
        reveal = min(len(bullets), int(t * 4.5) + 1)
        for i in range(reveal):
            y = 304 + i * 58
            draw.rounded_rectangle([80, y, 650, y + 46], radius=10, fill=(248, 250, 252), outline=BORDER_SLATE)
            draw.text((98, y + 10), bullets[i], font=FONT_BODY, fill=INK_DARK)

        fig, ax = plt.subplots(figsize=(5.3, 4.9), dpi=100)
        fig.patch.set_facecolor("#FFFFFF")
        xs = np.linspace(-3.5, 9.5, 200)
        ys = 0.25 * (xs - 3.0) ** 2 + 1.0
        ax.plot(xs, ys, color="#1D4ED8", linewidth=3)
        ax.fill_between(xs, ys, 0, color="#DBEAFE", alpha=0.45)

        cur_x = -2.8 + 5.8 * _ease_in_out(t)
        cur_y = 0.25 * (cur_x - 3.0) ** 2 + 1.0
        ax.scatter([cur_x], [cur_y], color="#E11D48", s=160, zorder=5)
        ax.scatter([3.0], [1.0], color="#059669", s=150, marker="*", zorder=6)
        ax.annotate(
            "Đáy thung lũng\n(Loss nhỏ nhất)",
            xy=(3.0, 1.15),
            xytext=(3.0, 5.2),
            ha="center",
            arrowprops=dict(arrowstyle="->", color="#059669", lw=2),
            fontsize=11,
            fontweight="bold",
            color="#059669",
        )
        ax.set_title("Trực giác: Tìm điểm thấp nhất của thung lũng", fontsize=12, fontweight="bold", color="#0F172A")
        ax.set_xlabel(r"Tham số mô hình $\theta$", fontsize=11)
        ax.set_ylabel(r"Hàm mất mát $L(\theta)$", fontsize=11)
        ax.set_ylim(0.2, 12.0)
        ax.grid(alpha=0.25)
        fig.tight_layout()
        plot_im = _fig_to_pil(fig, 520, 492)
        draw.rounded_rectangle([714, 92, 1236, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
        img.paste(plot_im, (715, 94))

        _draw_chrome(
            img,
            "Bài 1.3",
            "Giới thiệu Gradient Descent",
            "Gradient Descent giúp mô hình tự động chỉnh tham số để giảm hàm mất mát xuống mức thấp nhất.",
            g,
        )
        return img

    def scene2(t: float, g: float) -> Image.Image:
        img = Image.new("RGB", (WIDTH, HEIGHT), BG_PAPER)
        draw = ImageDraw.Draw(img, "RGBA")

        fig, ax = plt.subplots(figsize=(7.6, 4.9), dpi=100)
        fig.patch.set_facecolor("#FFFFFF")
        xs = np.linspace(-3.5, 9.5, 250)
        ys = (xs - 3.0) ** 2 + 2.0
        ax.plot(xs, ys, color="#0F172A", linewidth=2.5, label=r"$L(\theta) = (\theta - 3)^2 + 2$")

        theta = -2.0 + 9.5 * _ease_in_out(t)
        loss = (theta - 3.0) ** 2 + 2.0
        grad = 2.0 * (theta - 3.0)

        dx = np.linspace(theta - 2.2, theta + 2.2, 50)
        dy = loss + grad * (dx - theta)
        slope_color = "#1D4ED8" if grad < 0 else "#E11D48"
        ax.plot(dx, dy, color=slope_color, linewidth=3, linestyle="--", label=f"Tiếp tuyến (đạo hàm = {grad:+.1f})")
        ax.scatter([theta], [loss], color=slope_color, s=150, zorder=5)

        step_dir = 1.6 if grad < -0.5 else (-1.6 if grad > 0.5 else 0.0)
        if abs(step_dir) > 0:
            ax.annotate(
                "",
                xy=(theta + step_dir, 4.5),
                xytext=(theta, 4.5),
                arrowprops=dict(arrowstyle="->", color="#059669", lw=3.5),
            )
            ax.text(theta + step_dir * 0.5, 6.0, "Bước ngược\nhướng dốc", ha="center", color="#059669", fontweight="bold", fontsize=10)

        ax.set_ylim(0, 48)
        ax.set_xlim(-3.8, 9.8)
        ax.grid(alpha=0.25)
        ax.legend(loc="upper center", fontsize=10)
        ax.set_title("Đạo hàm chỉ hướng dốc lên → Ta bước hướng ngược lại", fontsize=12, fontweight="bold")
        fig.tight_layout()
        plot_im = _fig_to_pil(fig, 760, 492)
        draw.rounded_rectangle([48, 92, 812, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
        img.paste(plot_im, (50, 94))

        draw.rounded_rectangle([832, 92, 1236, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
        draw.text((860, 122), "Ý nghĩa của Đạo hàm", font=FONT_SUBTITLE_H, fill=INK_DARK)

        is_left = grad < 0
        box1_fill = COBALT_SOFT if is_left else (248, 250, 252)
        box2_fill = (255, 228, 230) if not is_left else (248, 250, 252)
        draw.rounded_rectangle([856, 178, 1212, 316], radius=12, fill=box1_fill, outline=BORDER_SLATE)
        draw.text((876, 194), "Bên trái đáy (θ < 3):", font=FONT_BODY_B, fill=COBALT)
        draw.text((876, 228), "Đạo hàm L'(θ) < 0 (dốc xuống)", font=FONT_BODY, fill=INK_DARK)
        draw.text((876, 262), "→ Trừ số âm = tăng θ (sang phải)", font=FONT_SMALL_B, fill=EMERALD)

        draw.rounded_rectangle([856, 336, 1212, 474], radius=12, fill=box2_fill, outline=BORDER_SLATE)
        draw.text((876, 352), "Bên phải đáy (θ > 3):", font=FONT_BODY_B, fill=ROSE)
        draw.text((876, 386), "Đạo hàm L'(θ) > 0 (dốc lên)", font=FONT_BODY, fill=INK_DARK)
        draw.text((876, 420), "→ Trừ số dương = giảm θ (sang trái)", font=FONT_SMALL_B, fill=EMERALD)

        draw.text((860, 508), f"Hiện tại: θ = {theta:.2f} | L'(θ) = {grad:+.2f}", font=FONT_BODY_B, fill=INK_DARK)

        _draw_chrome(
            img,
            "Đạo hàm",
            "Tiếp tuyến & Chiều di chuyển",
            "Đạo hàm âm thì tăng theta sang phải, đạo hàm dương thì giảm theta sang trái để tiến vào cực tiểu.",
            g,
        )
        return img

    def scene3(t: float, g: float) -> Image.Image:
        step_idx = min(10, int(t * 10.99))
        if step_idx not in scene3_cache:
            img = Image.new("RGB", (WIDTH, HEIGHT), BG_PAPER)
            draw = ImageDraw.Draw(img, "RGBA")

            lr = 0.25
            thetas = [-3.5]
            for _ in range(10):
                th = thetas[-1]
                thetas.append(th - lr * 2.0 * (th - 3.0))
            losses = [(th - 3.0) ** 2 for th in thetas]

            th_now = thetas[step_idx]
            ls_now = losses[step_idx]

            draw.rounded_rectangle([48, 86, 1236, 204], radius=14, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
            draw.text((76, 98), "Công thức cập nhật Gradient Descent (η = Learning Rate):", font=FONT_BODY_B, fill=INK_MUTED)
            # Paste crisp rendered LaTeX formula with STIX nabla and subscripts
            img.paste(formula_gd_img, (72, 128))

            draw.rounded_rectangle([830, 110, 1210, 180], radius=10, fill=EMERALD_SOFT)
            draw.text((852, 130), f"Bước {step_idx}/10   θ = {th_now:.3f}   Loss = {ls_now:.3f}", font=FONT_BODY_B, fill=EMERALD)

            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 3.7), dpi=100)
            fig.patch.set_facecolor("#FFFFFF")
            xs = np.linspace(-4.2, 5.2, 200)
            ax1.plot(xs, (xs - 3.0) ** 2, color="#94A3B8", linewidth=2)
            ax1.plot(thetas[: step_idx + 1], losses[: step_idx + 1], "o-", color="#1D4ED8", linewidth=2.2, markersize=6)
            ax1.scatter([th_now], [ls_now], color="#E11D48", s=130, zorder=6)
            ax1.set_title(r"Quỹ đạo tiến về cực tiểu $\theta^* = 3.0$", fontsize=11, fontweight="bold")
            ax1.set_xlabel(r"$\theta$")
            ax1.set_ylabel("Loss")
            ax1.grid(alpha=0.25)

            ax2.plot(range(step_idx + 1), losses[: step_idx + 1], "s-", color="#059669", linewidth=2.5, markersize=6)
            ax2.set_xlim(0, 10)
            ax2.set_ylim(-1, 46)
            ax2.set_title("Hàm mất mát giảm dần qua từng vòng lặp", fontsize=11, fontweight="bold")
            ax2.set_xlabel("Bước (Step t)")
            ax2.set_ylabel(r"Loss $L(\theta)$")
            ax2.grid(alpha=0.25)

            fig.tight_layout()
            plot_im = _fig_to_pil(fig, 1184, 372)
            draw.rounded_rectangle([48, 218, 1236, 594], radius=14, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
            img.paste(plot_im, (50, 220))
            scene3_cache[step_idx] = img

        frame = scene3_cache[step_idx].copy()
        _draw_chrome(
            frame,
            "Công thức",
            "Cập nhật tham số từng bước",
            "Áp dụng công thức theta mới bằng theta cũ trừ eta nhân đạo hàm, hàm mất mát giảm nhanh về gần 0.",
            g,
        )
        return frame

    def scene4(t: float, g: float) -> Image.Image:
        n_steps = min(8, int(t * 8.99)) + 1
        if n_steps not in scene4_cache:
            img = Image.new("RGB", (WIDTH, HEIGHT), BG_PAPER)
            draw = ImageDraw.Draw(img, "RGBA")

            configs = [
                ("η = 0.05 (Quá nhỏ)", 0.05, "#D97706", "Hội tụ rất chậm"),
                ("η = 0.25 (Tối ưu)", 0.25, "#059669", "Ổn định, hội tụ nhanh"),
                ("η = 1.05 (Quá lớn)", 1.05, "#E11D48", "Vượt đáy & phân kỳ!"),
            ]
            fig, axes = plt.subplots(1, 3, figsize=(11.8, 4.75), dpi=100)
            fig.patch.set_facecolor("#FFFFFF")
            xs = np.linspace(-6.5, 11.5, 220)

            for ax, (title, lr, col, note) in zip(axes, configs):
                pts = [-3.0]
                for _ in range(n_steps - 1):
                    cur = pts[-1]
                    pts.append(cur - lr * 2.0 * (cur - 3.0))
                pts_y = [(p - 3.0) ** 2 for p in pts]
                ax.plot(xs, (xs - 3.0) ** 2, color="#CBD5E1", linewidth=2)
                ax.plot(pts, pts_y, "o-", color=col, linewidth=2.2, markersize=5)
                ax.scatter([pts[-1]], [pts_y[-1]], color=col, s=110, zorder=5)
                ax.set_xlim(-6.5, 11.5)
                ax.set_ylim(-2, 62)
                ax.set_title(f"{title}\n({note})", fontsize=11, fontweight="bold", color=col)
                ax.grid(alpha=0.25)

            fig.tight_layout()
            plot_im = _fig_to_pil(fig, 1184, 488)
            draw.rounded_rectangle([48, 92, 1236, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
            img.paste(plot_im, (50, 94))
            scene4_cache[n_steps] = img

        frame = scene4_cache[n_steps].copy()
        _draw_chrome(
            frame,
            "Learning Rate",
            "So sánh 3 mức tốc độ học η",
            "Tốc độ học quá nhỏ khiến mô hình học chậm, quá lớn gây dao động vọt đáy, còn mức phù hợp sẽ hội tụ mượt.",
            g,
        )
        return frame

    def scene5(t: float, g: float) -> Image.Image:
        code_lines = [
            ("import numpy as np", (125, 211, 252)),
            ("", (255, 255, 255)),
            ("theta = -3.5          # Điểm khởi tạo ban đầu", (226, 232, 240)),
            ("lr = 0.25             # Tốc độ học (learning rate)", (226, 232, 240)),
            ("", (255, 255, 255)),
            ("for step in range(10):", (167, 243, 208)),
            ("    grad = 2.0 * (theta - 3.0)     # Đạo hàm của (theta - 3)^2", (248, 250, 252)),
            ("    theta = theta - lr * grad      # Bước ngược chiều gradient", (253, 230, 138)),
            ("    loss = (theta - 3.0) ** 2", (248, 250, 252)),
            ("    print(f'Bước {step+1}: theta={theta:.4f}, loss={loss:.5f}')", (196, 181, 253)),
        ]
        show_n = min(len(code_lines), int(t * (len(code_lines) + 2)) + 1)
        if show_n not in scene5_cache:
            img = Image.new("RGB", (WIDTH, HEIGHT), BG_PAPER)
            draw = ImageDraw.Draw(img, "RGBA")

            draw.rounded_rectangle([48, 92, 1236, 588], radius=16, fill=CODE_BG, outline=(51, 65, 85), width=2)
            draw.rounded_rectangle([48, 92, 1236, 144], radius=16, fill=(22, 27, 34))
            draw.text((76, 108), "gradient_descent_numpy.py  |  Thực hành trực tiếp trên TensorLab", font=FONT_BODY_B, fill=(226, 232, 240))

            for i in range(show_n):
                line_txt, color = code_lines[i]
                draw.text((84, 174 + i * 35), line_txt, font=FONT_CODE, fill=color)

            draw.rounded_rectangle([76, 526, 1204, 570], radius=10, fill=(29, 78, 216))
            cta = "Thử kéo thanh trượt tương tác & chạy code ví dụ ngay bên dưới Bài 1.3 trên TensorLab!"
            draw.text((104, 536), cta, font=FONT_BODY_B, fill=(255, 255, 255))
            scene5_cache[show_n] = img

        frame = scene5_cache[show_n].copy()
        _draw_chrome(
            frame,
            "Code NumPy",
            "Hiện thực hóa bằng Python",
            "Chỉ với vài dòng NumPy, bạn đã cài đặt xong Gradient Descent. Hãy thử nghiệm ngay dưới bài giảng nhé!",
            g,
        )
        return frame

    scenes = [
        {
            "narration": "Chào mừng bạn đến với Bài 1.3 trên TensorLab về thuật toán Gradient Descent. Hãy tưởng tượng bạn đang bịt mắt trên sườn đồi và muốn đi xuống đáy thung lũng thấp nhất bằng cách bước ngược hướng dốc.",
            "render": scene1,
        },
        {
            "narration": "Trong toán học, đạo hàm cho biết độ dốc của đường cong hàm mất mát. Nếu đang ở bên trái đáy, đạo hàm mang dấu âm nên ta tăng tham số sang phải. Nếu ở bên phải đáy, đạo hàm dương nên ta giảm tham số sang trái.",
            "render": scene2,
        },
        {
            "narration": "Công thức cốt lõi là theta mới bằng theta cũ trừ đi tốc độ học eta nhân với gradient. Quan sát biểu đồ, chỉ sau mười bước lặp, điểm đỏ đã trượt mượt mà về đúng cực tiểu và hàm mất mát giảm về không.",
            "render": scene3,
        },
        {
            "narration": "Chọn tốc độ học eta rất quan trọng. Nếu eta quá nhỏ, mô hình tiến về đích rất chậm. Nếu eta quá lớn, bước nhảy bị vọt qua đáy làm hàm mất mát nổ tung. Tốc độ học phù hợp giúp hội tụ nhanh và ổn định.",
            "render": scene4,
        },
        {
            "narration": "Cuối cùng, toàn bộ ý tưởng đó viết thành vòng lặp Python chỉ mất vài dòng NumPy. Hãy cuộn xuống để dùng thanh trượt tương tác và chạy thử code ngay trên trình duyệt.",
            "render": scene5,
        },
    ]
    _render_video(VIDEOS_DIR / "tensorlab_gradient_descent.mp4", scenes)


# ==============================================================================
# VIDEO 2: LINEAR REGRESSION & CLOSED-FORM NORMAL EQUATION (Khóa 2 · Bài 2.1)
# ==============================================================================
def build_linear_regression_video() -> None:
    print("Rendering Video 2: Linear Regression...")
    rng = np.random.default_rng(42)
    x_data = np.linspace(35, 135, 28) + rng.normal(0, 2.5, 28)
    y_data = 0.068 * x_data + 0.65 + rng.normal(0, 0.55, 28)
    slope_opt, intercept_opt = np.polyfit(x_data, y_data, 1)

    eq_yhat_box = _render_latex(r"$\hat{y} = w \cdot x + b$", fontsize=16, color="#0F172A", bg_hex="#F8FAFC")
    eq_normal_small = _render_latex(r"$\theta^* = (X_b^T X_b)^{-1} X_b^T y$", fontsize=13, color="#1D4ED8", bg_hex="#DBEAFE")
    eq_normal_large = _render_latex(r"$\theta^* = (X_b^T X_b)^{-1} X_b^T y$", fontsize=20, color="#1D4ED8", bg_hex="#DBEAFE")
    scene4_cache: dict[int, Image.Image] = {}

    def scene1(t: float, g: float) -> Image.Image:
        img = Image.new("RGB", (WIDTH, HEIGHT), BG_PAPER)
        draw = ImageDraw.Draw(img, "RGBA")

        draw.rounded_rectangle([48, 92, 1236, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
        draw.rounded_rectangle([84, 126, 310, 162], radius=8, fill=COBALT_SOFT)
        draw.text((100, 134), "KHÓA 2 · BÀI 2.1", font=FONT_SMALL_B, fill=COBALT)

        draw.text((84, 186), "Hồi quy Tuyến tính & Nghiệm đóng (Closed-Form)", font=FONT_TITLE, fill=INK_DARK)
        draw.text((84, 238), "Bài toán: Dự đoán giá nhà từ diện tích thực tế (tập dữ liệu housing_vn)", font=FONT_SUBTITLE_H, fill=COBALT)

        show_n = min(4, int(t * 4.5) + 1)
        boxes = [
            ("1. Dữ liệu (X, y)", ["Diện tích (m²)", "Giá bán (tỷ VNĐ)"]),
            ("2. Mô hình tuyến tính", ["__YHAT__", "Đường thẳng hồi quy"]),
            ("3. Hàm Loss MSE", ["Sai số bình phương", "trung bình (MSE)"]),
            ("4. Nghiệm tối ưu", ["Normal Equation:", "__NORMAL__"]),
        ]
        for idx in range(show_n):
            bx = 84 + idx * 284
            is_active = idx == show_n - 1
            fill = COBALT_SOFT if is_active else (248, 250, 252)
            draw.rounded_rectangle([bx, 314, bx + 256, 506], radius=14, fill=fill, outline=BORDER_SLATE, width=2)
            draw.text((bx + 18, 338), boxes[idx][0], font=FONT_BODY_B, fill=COBALT if is_active else INK_DARK)
            for li, line in enumerate(boxes[idx][1]):
                y_pos = 392 + li * 42
                if line == "__YHAT__":
                    if is_active:
                        eq_active = _render_latex(r"$\hat{y} = w \cdot x + b$", fontsize=16, color="#1D4ED8", bg_hex="#DBEAFE")
                        img.paste(eq_active, (bx + 18, y_pos - 6))
                    else:
                        img.paste(eq_yhat_box, (bx + 18, y_pos - 6))
                elif line == "__NORMAL__":
                    if is_active:
                        img.paste(eq_normal_small, (bx + 14, y_pos - 4))
                    else:
                        eq_muted = _render_latex(r"$\theta^* = (X_b^T X_b)^{-1} X_b^T y$", fontsize=13, color="#1D4ED8", bg_hex="#F8FAFC")
                        img.paste(eq_muted, (bx + 14, y_pos - 4))
                else:
                    draw.text((bx + 18, y_pos), line, font=FONT_SMALL_B, fill=INK_MUTED)
            if idx < 3 and idx + 1 < show_n:
                draw.text((bx + 262, 392), "→", font=FONT_SUBTITLE_H, fill=COBALT)

        _draw_chrome(
            img,
            "Bài 2.1",
            "Quy trình Hồi quy Tuyến tính",
            "Hồi quy tuyến tính tìm một đường thẳng khớp dữ liệu nhất bằng cách cực tiểu hóa sai số bình phương trung bình MSE.",
            g,
        )
        return img

    def scene2(t: float, g: float) -> Image.Image:
        img = Image.new("RGB", (WIDTH, HEIGHT), BG_PAPER)
        draw = ImageDraw.Draw(img, "RGBA")

        e = _ease_in_out(t)
        w_cur = 0.015 * (1 - e) + slope_opt * e
        b_cur = 4.2 * (1 - e) + intercept_opt * e
        y_pred = w_cur * x_data + b_cur
        mse = float(np.mean((y_data - y_pred) ** 2))

        fig, ax = plt.subplots(figsize=(7.7, 4.9), dpi=100)
        fig.patch.set_facecolor("#FFFFFF")
        ax.scatter(x_data, y_data, color="#1D4ED8", s=55, alpha=0.85, label="Dữ liệu thực tế housing_vn")
        x_line = np.array([30.0, 140.0])
        ax.plot(x_line, w_cur * x_line + b_cur, color="#E11D48", linewidth=3, label=rf"$\hat{{y}} = {w_cur:.3f}x + {b_cur:.2f}$")
        ax.set_xlim(28, 142)
        ax.set_ylim(1.5, 11.5)
        ax.set_xlabel("Diện tích (m²)", fontsize=11)
        ax.set_ylabel("Giá nhà (tỷ VNĐ)", fontsize=11)
        ax.set_title("Đường hồi quy xoay dần về vị trí khớp dữ liệu tối ưu", fontsize=12, fontweight="bold")
        ax.legend(loc="upper left", fontsize=10)
        ax.grid(alpha=0.25)
        fig.tight_layout()
        plot_im = _fig_to_pil(fig, 768, 492)
        draw.rounded_rectangle([48, 92, 820, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
        img.paste(plot_im, (50, 94))

        draw.rounded_rectangle([840, 92, 1236, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
        draw.text((868, 124), "Thông số đang cập nhật", font=FONT_SUBTITLE_H, fill=INK_DARK)
        draw.rounded_rectangle([868, 184, 1208, 280], radius=12, fill=COBALT_SOFT)
        draw.text((888, 200), f"Trọng số w = {w_cur:.4f}", font=FONT_BODY_B, fill=COBALT)
        draw.text((888, 236), f"Độ lệch b = {b_cur:.3f}", font=FONT_BODY_B, fill=COBALT)

        mse_fill = EMERALD_SOFT if mse < 0.6 else (255, 228, 230)
        mse_col = EMERALD if mse < 0.6 else ROSE
        draw.rounded_rectangle([868, 304, 1208, 410], radius=12, fill=mse_fill)
        draw.text((888, 322), "Sai số MSE hiện tại:", font=FONT_BODY, fill=INK_DARK)
        draw.text((888, 356), f"{mse:.4f}", font=FONT_TITLE, fill=mse_col)

        draw.text((868, 444), "Mỗi điểm xanh là 1 căn nhà.", font=FONT_BODY, fill=INK_MUTED)
        draw.text((868, 478), "Khi đường đỏ áp sát cụm điểm,", font=FONT_BODY, fill=INK_MUTED)
        draw.text((868, 512), "giá trị MSE giảm rõ rệt!", font=FONT_BODY_B, fill=EMERALD)

        _draw_chrome(
            img,
            "Khớp dữ liệu",
            "Tìm đường thẳng dự đoán tuyến tính",
            "Quan sát đường màu đỏ xoay dần để ôm sát các điểm dữ liệu thực tế, đưa sai số MSE xuống mức thấp nhất.",
            g,
        )
        return img

    def scene3(t: float, g: float) -> Image.Image:
        img = Image.new("RGB", (WIDTH, HEIGHT), BG_PAPER)
        draw = ImageDraw.Draw(img, "RGBA")

        e = _ease_in_out(t)
        w_cur = 0.03 * (1 - e) + slope_opt * e
        b_cur = 3.1 * (1 - e) + intercept_opt * e
        y_pred = w_cur * x_data + b_cur

        fig, ax = plt.subplots(figsize=(6.8, 4.9), dpi=100)
        fig.patch.set_facecolor("#FFFFFF")
        for xi, yi, ypi in zip(x_data, y_data, y_pred):
            ax.plot([xi, xi], [yi, ypi], color="#F59E0B", linewidth=1.6, alpha=0.85)
        ax.scatter(x_data, y_data, color="#1D4ED8", s=50, zorder=4)
        x_line = np.array([30.0, 140.0])
        ax.plot(x_line, w_cur * x_line + b_cur, color="#059669", linewidth=3, zorder=5)
        ax.set_xlim(28, 142)
        ax.set_ylim(1.5, 11.5)
        ax.set_title(r"Đoạn thẳng vàng là phần dư $(y_i - \hat{y}_i)$ cần tối thiểu hóa", fontsize=11, fontweight="bold")
        ax.grid(alpha=0.25)
        fig.tight_layout()
        plot_im = _fig_to_pil(fig, 680, 492)
        draw.rounded_rectangle([48, 92, 732, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
        img.paste(plot_im, (50, 94))

        draw.rounded_rectangle([752, 92, 1236, 588], radius=16, fill=CARD_WHITE, outline=BORDER_SLATE, width=2)
        draw.text((782, 124), "Nghiệm đóng (Normal Equation)", font=FONT_SUBTITLE_H, fill=INK_DARK)
        draw.text((782, 168), "Đặt đạo hàm MSE theo θ bằng 0:", font=FONT_BODY, fill=INK_MUTED)
        draw.rounded_rectangle([782, 212, 1204, 306], radius=12, fill=COBALT_SOFT)
        eq_x = 782 + (422 - eq_normal_large.width) // 2
        eq_y = 212 + (94 - eq_normal_large.height) // 2
        img.paste(eq_normal_large, (eq_x, eq_y))

        notes = [
            "• Không cần chọn learning rate.",
            "• Tính trực tiếp 1 lần cho ra đáp án.",
            "• Trong code dùng np.linalg.pinv(XbᵀXb)",
            "  để tránh lỗi ma trận suy biến.",
        ]
        for i, n in enumerate(notes):
            draw.text((782, 342 + i * 44), n, font=FONT_BODY, fill=INK_DARK)

        _draw_chrome(
            img,
            "Nghiệm đóng",
            "Sai số phần dư & Normal Equation",
            "Bằng cách giải phương trình đạo hàm bằng không, ta thu được nghiệm giải tích chính xác chỉ sau một phép tính ma trận.",
            g,
        )
        return img

    def scene4(t: float, g: float) -> Image.Image:
        code_lines = [
            ("import numpy as np", (125, 211, 252)),
            ("", (255, 255, 255)),
            ('df = load_dataset("housing_vn")', (167, 243, 208)),
            ('X = df[["area_m2", "bedrooms"]].to_numpy()', (248, 250, 252)),
            ('y = df["price_billion_vnd"].to_numpy()', (248, 250, 252)),
            ("", (255, 255, 255)),
            ("# Thêm cột 1 để gộp bias b vào vector tham số theta", (148, 163, 184)),
            ("Xb = np.c_[np.ones(len(X)), X]", (248, 250, 252)),
            ("theta = np.linalg.pinv(Xb.T @ Xb) @ Xb.T @ y", (253, 230, 138)),
            ('print("Hệ số tối ưu:", np.round(theta, 4))', (196, 181, 253)),
        ]
        show_n = min(len(code_lines), int(t * (len(code_lines) + 2)) + 1)
        if show_n not in scene4_cache:
            img = Image.new("RGB", (WIDTH, HEIGHT), BG_PAPER)
            draw = ImageDraw.Draw(img, "RGBA")

            draw.rounded_rectangle([48, 92, 1236, 588], radius=16, fill=CODE_BG, outline=(51, 65, 85), width=2)
            draw.rounded_rectangle([48, 92, 1236, 144], radius=16, fill=(22, 27, 34))
            draw.text((76, 108), "normal_equation_housing.py  |  Chạy với dữ liệu housing_vn trên TensorLab", font=FONT_BODY_B, fill=(226, 232, 240))

            for i in range(show_n):
                line_txt, color = code_lines[i]
                draw.text((84, 174 + i * 35), line_txt, font=FONT_CODE, fill=color)

            draw.rounded_rectangle([76, 526, 1204, 570], radius=10, fill=(29, 78, 216))
            draw.text((104, 536), "Thử kéo thanh trượt (w, b) & chạy code load_dataset('housing_vn') ngay dưới Bài 2.1!", font=FONT_BODY_B, fill=(255, 255, 255))
            scene4_cache[show_n] = img

        frame = scene4_cache[show_n].copy()
        _draw_chrome(
            frame,
            "Code thực hành",
            "Áp dụng lên bộ dữ liệu housing_vn",
            "Chỉ cần thêm cột số 1 cho hệ số chặn và dùng np.linalg.pinv, bạn có thể dự đoán giá nhà ngay trên TensorLab.",
            g,
        )
        return frame

    scenes = [
        {
            "narration": "Chào mừng bạn đến với Bài 2.1 trên TensorLab về Hồi quy Tuyến tính. Mục tiêu của mô hình là tìm một đường thẳng y mũ bằng w nhân x cộng b để dự đoán giá nhà dựa trên diện tích thực tế.",
            "render": scene1,
        },
        {
            "narration": "Quan sát đồ thị tập dữ liệu giá nhà Việt Nam. Khi trọng số w và độ lệch b tiến dần về giá trị tối ưu, đường thẳng màu đỏ ôm sát các điểm dữ liệu và sai số MSE giảm xuống rất nhanh.",
            "render": scene2,
        },
        {
            "narration": "Những đoạn màu vàng chính là sai số giữa giá thật và giá dự đoán. Để tối thiểu hóa tổng bình phương các đoạn này, ta dùng nghiệm đóng Normal Equation với phép nghịch đảo giả ma trận mà không cần lặp.",
            "render": scene3,
        },
        {
            "narration": "Cuối cùng, hãy xem cách viết bằng NumPy trên tập dữ liệu housing_vn của TensorLab. Bạn có thể bấm chạy thử ví dụ và hoàn thành bài tập lập trình ngay bên dưới bài học.",
            "render": scene4,
        },
    ]
    _render_video(VIDEOS_DIR / "tensorlab_linear_regression.mp4", scenes)


if __name__ == "__main__":
    build_gradient_descent_video()
    build_linear_regression_video()
    print("Done generating fixed TensorLab explainer videos.")
