# AB-tts: Transcrição de áudio e vídeo para texto do Aquiles_Bachira

Script em Python que transcreve ficheiros de áudio e vídeo (`.mp3`, `.m4a`, `.mp4`, `.wav`, etc.) para texto, **inteiramente na tua máquina**. Usa o [faster-whisper](https://github.com/SYSTRAN/faster-whisper), uma implementação rápida do modelo Whisper da OpenAI.

- Gratuito e offline (a internet só é usada para descarregar o modelo uma vez)
- O áudio nunca sai do teu computador
- Aceita um ficheiro ou uma pasta inteira (o modelo é carregado só uma vez)
- Gera um `.txt` com o texto corrido e um `.srt` com legendas e tempos
- Traduz as legendas com o `traduzir.py` (offline, via Argos Translate)
- Funciona bem em português

## Requisitos

- Python 3.10 ou superior
- [uv](https://docs.astral.sh/uv/) (gestor de pacotes e ambientes)
- Cerca de 500 MB livres para o modelo `small`
- Cerca de 120 MB extra para o `torch`, se usares a tradução
- Windows, Linux ou macOS (o ffmpeg não é necessário)

## Instalação

Dentro da pasta do projecto:

```
uv init --bare
uv add faster-whisper "av>=13,<16"
```

> **Nota:** o `av` está limitado a versões abaixo da 16 porque as versões mais recentes removeram o argumento `metadata_errors`, que o `faster-whisper` 1.2.1 ainda usa. Sem este limite aparece o erro `TypeError: open() got an unexpected keyword argument 'metadata_errors'`.

Para usar a tradução de legendas (opcional):

```
uv add argostranslate
```

## Uso

```
uv run main.py <ficheiro_ou_pasta> [modelo] [idioma]
```

| Argumento           | Obrigatório | Padrão  | Descrição                                     |
| ------------------- | ----------- | ------- | --------------------------------------------- |
| `ficheiro_ou_pasta` | Sim         | -       | Caminho de um áudio/vídeo ou de uma pasta     |
| `modelo`            | Não         | `small` | `tiny`, `base`, `small`, `medium`, `large-v3` |
| `idioma`            | Não         | `pt`    | Código do idioma (`pt`, `en`, `es`, `fr`...)  |

Formatos aceites: `.mp4`, `.mp3`, `.m4a`, `.wav`, `.mkv`, `.mov`, `.avi`, `.webm`, `.flac`, `.ogg`.

### Exemplos

```
uv run main.py audios/audio.m4a
uv run main.py audios/reuniao.mp3 medium
uv run main.py audios/videos small pt
uv run main.py videos/talk.mp4 small en
```

Quando é indicada uma pasta, todos os ficheiros suportados dentro dela são transcritos (sem entrar em subpastas). Podes misturar áudio e vídeo na mesma pasta.

## Resultado

Os ficheiros são criados ao lado do original, com o mesmo nome:

```
audios/
├── audio.m4a
├── audio.txt    # texto corrido
└── audio.srt    # legendas com tempos
```

Se já existirem ficheiros com esse nome, são substituídos.

## Tradução das legendas

O Whisper só transcreve. Para traduzir as legendas usa o `traduzir.py`, que recorre ao [Argos Translate](https://github.com/argosopentech/argos-translate) (offline, depois de descarregar o pacote do par de línguas).

```
uv run traduzir.py <ficheiro.srt> <de> <para>
```

Exemplo:

```
uv run traduzir.py audios/videos/v1.srt pt en
```

Cria `v1.en.srt` ao lado do original.

- Na primeira vez que usas um par de línguas, o pacote é descarregado automaticamente.
- Alguns pares sem inglês (por exemplo `pt` para `fr`) podem não existir directamente. Nesse caso, traduz primeiro para `en` e depois de `en` para a língua pretendida.
- A tradução é feita linha a linha, por isso os tempos ficam certos, mas frases partidas entre legendas podem perder contexto.
- Isto gera legendas ou texto traduzido. Não gera dobragem.

## Modelos

Todos são gratuitos (licença MIT). Quanto maior o modelo, mais preciso e mais lento.

| Modelo     | Tamanho | RAM aprox. | Velocidade em CPU   | Precisão                  |
| ---------- | ------- | ---------- | ------------------- | ------------------------- |
| `tiny`     | ~75 MB  | ~1 GB      | Muito rápido        | Baixa                     |
| `base`     | ~145 MB | ~1 GB      | Rápido              | Razoável, bom para testes |
| `small`    | ~485 MB | 1 a 2 GB   | Médio               | Boa, melhor equilíbrio    |
| `medium`   | ~1,5 GB | 3 a 5 GB   | Lento               | Muito boa                 |
| `large-v3` | ~3 GB   | 5 a 8 GB   | Muito lento sem GPU | A melhor                  |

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

**`Ficheiro não encontrado` / `Caminho não encontrado`**
Confirma o nome da pasta e a extensão do ficheiro. O caminho é relativo à pasta onde corres o comando.

**`Nenhum ficheiro de áudio ou vídeo encontrado`**
A pasta indicada não tem ficheiros com as extensões suportadas. O script não entra em subpastas.

**`.venv` corrompido (`not a valid Python environment`)**
Fecha o terminal e o editor, apaga a pasta `.venv` (repete o `rmdir /s /q .venv` se disser que não está vazia) e corre `uv sync`. Se necessário, usa `uv venv --clear`.

**Aviso do `HF_TOKEN`**
Pode ser ignorado. Só diz respeito a limites de download do Hugging Face.

**Erros de transcrição em português**
Áudio com ruído ou sobreposição de vozes pode gerar erros. Experimenta o modelo `medium` e, se for preciso, revê o texto final.

**`Sem pacote directo de->para` na tradução**
Esse par de línguas não existe no Argos. Traduz primeiro para `en` e depois de `en` para a língua pretendida.

## Estrutura

```
tts/
├── main.py          # transcrição (ficheiro ou pasta)
├── traduzir.py      # tradução de legendas .srt
├── pyproject.toml   # dependências (gerido pelo uv)
├── audios/          # ficheiros de entrada (opcional)
└── README.md
```

## Tecnologias

- [Python](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- [Whisper](https://github.com/openai/whisper) (modelo original da OpenAI)
- [Argos Translate](https://github.com/argosopentech/argos-translate)
