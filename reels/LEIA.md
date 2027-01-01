# Reels (1-1-2027)
Reel 1 «Eles já te viram»: `sr.py n...` amplia `img/ygg/m/n.webp` 4x (RealESRGAN_x4plus.pth) e calcula a profundidade (MiDaS model-f6b98070.onnx), ambos das releases do GitHub; `motor.py ver` mostra um fotograma por cena e `motor.py 0 1 …` grava cada cena (lista `S`); `som.py` faz a mistura com os sons de `snd/`. Correr tudo na mesma pasta, com `g700.ttf` (Grenze convertida de `fontes/`) e `logo4.png` (logótipo ampliado). Juntar com ffmpeg concat.

## Reel 2 (1-1-2027): personagens a mexer
`bonecos.py` = articulações de cada imagem (grelha 0-20: rodar, piscar, vento, água, brilho, bafo, raios). `python3 sr.py g15 193 ...` (g = img/cl), `python3 motor2.py tira 0 1` (8 fotogramas por cena), `python3 motor2.py 0 1 ...` (grava d00.mp4...), `python3 som2.py` (som2.f32); juntar com ffmpeg concat.

## Reel 3 (1-1-2027): personagem separado do cenário
`recorte.py` (ISNet, `mod/isnet.onnx`, releases do rembg) -> `camadas.py` (contornos à mão + GrabCut + PyMatting; LaMa `mod/lama.pt`, releases Sanster/models, pinta o cenário) -> `im/<n>_f.png` e `im/<n>_b.png`; `motor3.py` junta as duas camadas (grava e00.mp4...). O som é o `som2.py`. BiRefNet não cabe na memória (8 GB).

## Reel 4 (1-1-2027): acabamento
`motor4.py`: desfoque de movimento (8 amostras por fotograma na ação, 3 nas calmas; `SS=1` para pré-ver), luz que bate no personagem (normais tiradas da profundidade), orla, halo e salpicos. `bonecos.py`: `kf` passou a mola (peso e balanço) e `X` tem aproximação, luzes e salpicos por imagem. Grava f00.mp4..., cerca de 10 min ao todo.

## Reel 4, 2.ª versão (1-1-2027)
`motor5.py` e `som5.py`. O Mestre tirou o lobo branco (447), o crocodilo (334) e o gigante de fogo (777, sem cabeça na imagem). Regra que ficou: nada de oscilações rápidas (braços, patas, mandíbulas); o galope vai em câmara lenta. Corvo = `grasnido` (900-3500 Hz), não `rugido`.
