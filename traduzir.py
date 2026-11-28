import sys
from pathlib import Path

import argostranslate.package as pkg
import argostranslate.translate as tr


def garantir_pacote(de: str, para: str) -> None:
    codigos = {l.code for l in tr.get_installed_languages()}
    if de in codigos and para in codigos:
        try:
            tr.translate("teste", de, para)
            return
        except Exception:
            pass
    print(f"A descarregar o pacote {de}->{para}...")
    pkg.update_package_index()
    for p in pkg.get_available_packages():
        if p.from_code == de and p.to_code == para:
            pkg.install_from_path(p.download())
            return
    sys.exit(f"Sem pacote directo {de}->{para}. Traduz primeiro para 'en'.")


def traduzir_srt(origem: Path, destino: Path, de: str, para: str) -> None:
    linhas = origem.read_text(encoding="utf-8").splitlines()
    saida = []
    for l in linhas:
        if not l.strip() or l.strip().isdigit() or "-->" in l:
            saida.append(l)
        else:
            saida.append(tr.translate(l, de, para))
    destino.write_text("\n".join(saida), encoding="utf-8")


def listar_srt(caminho: Path, para: str) -> list[Path]:
    if caminho.is_file():
        return [caminho]
    if caminho.is_dir():
        return sorted(
            f
            for f in caminho.glob("*.srt")
            if len(f.suffixes) < 2  # salta v1.en.srt, v1.fr.srt, etc.
        )
    sys.exit(f"Caminho não encontrado: {caminho}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit("Uso: uv run traduzir.py <ficheiro.srt ou pasta> <de> <para>")

    alvo, de, para = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    ficheiros = listar_srt(alvo, para)
    if not ficheiros:
        sys.exit("Nenhum .srt encontrado.")

    garantir_pacote(de, para)
    for n, srt in enumerate(ficheiros, start=1):
        destino = srt.with_suffix(f".{para}.srt")
        print(f"[{n}/{len(ficheiros)}] {srt.name} -> {destino.name}")
        traduzir_srt(srt, destino, de, para)
    print("Concluído.")
