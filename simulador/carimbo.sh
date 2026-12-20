#!/bin/sh
# Antes de cada publicação: muda o BUILD do index.html e o version.txt (o jogo usa-os para não ficar com páginas velhas no telemóvel).
cd "$(dirname "$0")/.." && id=$(date -u +%Y%m%d%H%M%S) && sed -i 's/var BUILD="[^"]*"/var BUILD="'$id'"/' index.html && printf '%s\n' "$id" > version.txt && grep -o 'var BUILD="[^"]*"' index.html
