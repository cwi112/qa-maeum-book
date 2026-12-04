# 테스트 화면 녹화(mp4)를 README에 넣을 GIF로 바꾸는 도구
# 실행: .venv\Scripts\python -m pip install -r tools\requirements.txt (처음 한 번)
#       .venv\Scripts\python tools\make_gif.py
# 입력: reports\videos\*.mp4 (RECORD_SCREEN=1로 pytest를 돌리면 생김)
# 출력: docs\images\<테스트 이름>.gif

# 명령줄 인자(초당 장면 수·가로 크기)를 읽는 표준 도구
import argparse
# 파일·폴더 경로를 다루는 표준 도구
from pathlib import Path

# 영상을 장면(프레임)별로 읽어 주는 도구 (ffmpeg 프로그램이 함께 설치됨)
import imageio_ffmpeg
# 그림을 다루고 GIF로 저장하는 도구
from PIL import Image

# 이 파일(tools\make_gif.py) 기준으로 저장소 맨 위 폴더
ROOT = Path(__file__).resolve().parent.parent
VIDEO_DIR = ROOT / "reports" / "videos"
# 마지막 장면(테스트 결과)을 멈춰 보여 줄 시간 (밀리초, 3000 = 3초)
HOLD_LAST_MS = 3000
GIF_DIR = ROOT / "docs" / "images"
# README에서 쓰는 GIF 파일 이름 (한글 파일 이름은 주소가 길어져서 영어로 바꿈). 없는 테스트는 테스트 이름 그대로
GIF_NAMES = {
    "test_보낸기록_추가하면_목록에_보인다": "add_entry",
    "test_이름없이_저장하면_저장되지_않는다": "empty_name",
}


def to_gif(video: Path, gif: Path, fps: int, width: int) -> None:
    """영상 하나를 GIF 하나로 바꾼다."""
    # ffmpeg에 "초당 fps장, 가로 width 픽셀로 줄여서" 장면을 달라고 한다 (세로는 비율 유지)
    reader = imageio_ffmpeg.read_frames(
        str(video), output_params=["-vf", f"fps={fps},scale={width}:-2"]
    )
    # 첫 번째 값은 영상 정보(크기 등)
    meta = next(reader)
    size = meta["size"]
    # 나머지는 장면 하나하나의 RGB 바이트 → 그림으로 바꾸고, GIF용 256색으로 줄인다
    frames = [
        Image.frombytes("RGB", size, data).quantize(colors=128, method=Image.Quantize.MEDIANCUT)
        for data in reader
    ]
    # 장면마다 보여 줄 시간(밀리초). 마지막 장면(테스트 결과 화면)은 오래 멈춰 둔다
    # → 반복 재생할 때 결과를 보기 전에 첫 화면(로그인)으로 튀어 보이지 않게
    durations = [int(1000 / fps)] * len(frames)
    durations[-1] = HOLD_LAST_MS
    # 첫 장면에 나머지를 이어 붙여 GIF로 저장
    frames[0].save(
        gif,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,  # 0 = 무한 반복
        optimize=True,
    )
    print(f"{gif.name}: {len(frames)}장, {gif.stat().st_size / 1024 / 1024:.1f}MB")


def main() -> None:
    parser = argparse.ArgumentParser(description="테스트 녹화 mp4 → GIF")
    parser.add_argument("--fps", type=int, default=6, help="초당 장면 수 (작을수록 파일이 작음)")
    parser.add_argument("--width", type=int, default=270, help="GIF 가로 크기(픽셀)")
    args = parser.parse_args()

    videos = sorted(VIDEO_DIR.glob("*.mp4"))
    if not videos:
        raise SystemExit(f"영상이 없습니다: {VIDEO_DIR}\n먼저 RECORD_SCREEN=1 로 pytest를 실행하세요.")
    GIF_DIR.mkdir(parents=True, exist_ok=True)
    for video in videos:
        name = GIF_NAMES.get(video.stem, video.stem)
        to_gif(video, GIF_DIR / f"{name}.gif", args.fps, args.width)


if __name__ == "__main__":
    main()
