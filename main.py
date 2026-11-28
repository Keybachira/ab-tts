import sys
from pathlib import Path

from faster_whisper import WhisperModel

EXTENSOES = {
    ".mp4",
    ".mp3",
    ".m4a",
    ".wav",
    ".mkv",
    ".mov",
    ".avi",
    ".webm",
    ".flac",
    ".ogg",
}


def formatar_tempo(segundos: float) -> str:
    h = int(segundos // 3600)
    m = int((segundos % 3600) // 60)
    s = int(segundos % 60)
    ms = int((segundos - int(segundos)) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def transcrever_ficheiro(model: WhisperModel, video: Path, idioma: str) -> None:
    print(f"\n=== {video.name} ===")
    segmentos, info = model.transcribe(str(video), language=idioma, vad_filter=True)

    texto = []
    legendas = []
    for i, seg in enumerate(segmentos, start=1):
        linha = seg.text.strip()
        texto.append(linha)
        legendas.append(
            f"{i}\n{formatar_tempo(seg.start)} --> {formatar_tempo(seg.end)}\n{linha}\n"
        )
        print(f"[{seg.start:7.1f}s] {linha}")

    video.with_suffix(".txt").write_text("\n".join(texto), encoding="utf-8")
    video.with_suffix(".srt").write_text("\n".join(legendas), encoding="utf-8")
    print(
        f"Concluído: {video.with_suffix('.txt').name} e {video.with_suffix('.srt').name}"
    )


def listar_ficheiros(caminho: Path) -> list[Path]:
    if caminho.is_file():
        return [caminho]
    if caminho.is_dir():
        return sorted(
            f
            for f in caminho.iterdir()
            if f.is_file() and f.suffix.lower() in EXTENSOES
        )
    sys.exit(f"Caminho não encontrado: {caminho}")


def transcrever(caminho: str, modelo: str = "small", idioma: str = "pt") -> None:
    ficheiros = listar_ficheiros(Path(caminho))
    if not ficheiros:
        sys.exit("Nenhum ficheiro de áudio ou vídeo encontrado.")

    print(f"A carregar o modelo '{modelo}' (na primeira vez faz download)...")
    model = WhisperModel(modelo, device="cpu", compute_type="int8")

    for n, f in enumerate(ficheiros, start=1):
        print(f"\n[{n}/{len(ficheiros)}]", end="")
        transcrever_ficheiro(model, f, idioma)

    print(f"\nTudo pronto: {len(ficheiros)} ficheiro(s) transcrito(s).")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Uso: uv run main.py <ficheiro_ou_pasta> [modelo] [idioma]")

    transcrever(
        sys.argv[1],
        sys.argv[2] if len(sys.argv) > 2 else "small",
        sys.argv[3] if len(sys.argv) > 3 else "pt",
    )
