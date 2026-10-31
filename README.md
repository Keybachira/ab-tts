# AB-tts: Transcrição de áudio e vídeo para texto do Aquiles_Bachira

Script em Python que transcreve ficheiros de áudio e vídeo (`.mp3`, `.m4a`, `.mp4`, `.wav`, etc.) para texto, **inteiramente na tua máquina**. Usa o [faster-whisper](https://github.com/SYSTRAN/faster-whisper), uma implementação rápida do modelo Whisper da OpenAI.

- Gratuito e offline (a internet só é usada para descarregar o modelo uma vez)
- O áudio nunca sai do teu computador
- Gera um `.txt` com o texto corrido e um `.srt` com legendas e tempos
- Funciona bem em português

## Requisitos

- Python 3.10 ou superior
- [uv](https://docs.astral.sh/uv/) (gestor de pacotes e ambientes)
- Cerca de 500 MB livres para o modelo `small`
- Windows, Linux ou macOS (o ffmpeg não é necessário)

## Instalação

Dentro da pasta do projecto:

```
uv init --bare
uv add faster-whisper "av>=13,<16"
```

> **Nota:** o `av` está limitado a versões abaixo da 16 porque as versões mais recentes removeram o argumento `metadata_errors`, que o `faster-whisper` 1.2.1 ainda usa. Sem este limite aparece o erro `TypeError: open() got an unexpected keyword argument 'metadata_errors'`.

## Uso

```
uv run main.py <ficheiro> [modelo] [idioma]
```

| Argumento  | Obrigatório | Padrão  | Descrição                                   |
|------------|-------------|---------|---------------------------------------------|
| `ficheiro` | Sim         | -       | Caminho do áudio ou vídeo                   |
| `modelo`   | Não         | `small` | `tiny`, `base`, `small`, `medium`, `large-v3` |
| `idioma`   | Não         | `pt`    | Código do idioma (`pt`, `en`, `es`, `fr`...)  |

### Exemplos

```
uv run main.py audios/audio.m4a
uv run main.py audios/reuniao.mp3 medium
uv run main.py videos/entrevista.mp4 small pt
uv run main.py videos/talk.mp4 small en
```

## Resultado

Os ficheiros são criados ao lado do original, com o mesmo nome:

```
audios/
├── audio.m4a
├── audio.txt    # texto corrido
└── audio.srt    # legendas com tempos
```

Se já existirem ficheiros com esse nome, são substituídos.

## Modelos

Todos são gratuitos (licença MIT). Quanto maior o modelo, mais preciso e mais lento.

| Modelo     | Tamanho | RAM aprox. | Velocidade em CPU | Precisão                     |
|------------|---------|------------|-------------------|------------------------------|
| `tiny`     | ~75 MB  | ~1 GB      | Muito rápido      | Baixa                        |
| `base`     | ~145 MB | ~1 GB      | Rápido            | Razoável, bom para testes    |
| `small`    | ~485 MB | 1 a 2 GB   | Médio             | Boa, melhor equilíbrio       |
| `medium`   | ~1,5 GB | 3 a 5 GB   | Lento             | Muito boa                    |
| `large-v3` | ~3 GB   | 5 a 8 GB   | Muito lento sem GPU | A melhor                   |

**Recomendação:**

- `small` para o dia-a-dia
- `medium` para áudio com ruído, sotaque forte ou várias pessoas a falar
- `large-v3` só com placa NVIDIA ou quando a qualidade máxima for prioridade
- `tiny` e `base` apenas para testar

Na primeira vez que usares cada modelo, ele é descarregado do Hugging Face e guardado em cache:

```
C:\Users\<utilizador>\.cache\huggingface\hub
```

Para libertar espaço, apaga a pasta do modelo (por exemplo `faster-whisper-small`). Será descarregado de novo quando precisares.

## Usar GPU (opcional)

Com uma placa NVIDIA e CUDA instalado, em `main.py` troca:

```python
model = WhisperModel(modelo, device="cpu", compute_type="int8")
```

por:

```python
model = WhisperModel(modelo, device="cuda", compute_type="float16")
```

A transcrição fica muito mais rápida, especialmente com `medium` e `large-v3`.

## Resolução de problemas

**`error: No pyproject.toml found`**
Corre `uv init --bare` na pasta do projecto antes do `uv add`.

**`TypeError: open() got an unexpected keyword argument 'metadata_errors'`**
Versão do `av` demasiado recente. Corre `uv add "av>=13,<16"`.

**`Ficheiro não encontrado`**
Confirma o nome da pasta e a extensão do ficheiro. O caminho é relativo à pasta onde corres o comando.

**`.venv` corrompido (`not a valid Python environment`)**
Fecha o terminal e o editor, apaga a pasta `.venv` (repete o `rmdir /s /q .venv` se disser que não está vazia) e corre `uv sync`. Se necessário, usa `uv venv --clear`.

**Aviso do `HF_TOKEN`**
Pode ser ignorado. Só diz respeito a limites de download do Hugging Face.

**Erros de transcrição em português**
Áudio com ruído ou sobreposição de vozes pode gerar erros. Experimenta o modelo `medium` e, se for preciso, revê o texto final.

## Estrutura

```
tts/
├── main.py          # script de transcrição
├── pyproject.toml   # dependências (gerido pelo uv)
├── audios/          # ficheiros de entrada (opcional)
└── README.md
```

## Tecnologias

- [Python](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- [Whisper](https://github.com/openai/whisper) (modelo original da OpenAI)