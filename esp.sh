#!/bin/bash
# Compila, grava e monitora a estação pela linha de comando.
#   ./esp.sh compilar
#   ./esp.sh gravar              compila e grava na placa
#   ./esp.sh monitor [segundos]  monitor serial (sem segundos: até Ctrl+C)
#   ./esp.sh portas
# Para escolher a porta: PORTA=/dev/cu.usbmodem01 ./esp.sh gravar
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")" && pwd)"
FQBN="esp32:esp32:lolin_s2_mini:PartitionScheme=no_ota"
# O arduino-cli exige que a pasta tenha o nome do .ino, então compila uma cópia.
SKETCH="$RAIZ/build/estacao_meteo"
SAIDA="$RAIZ/build/saida"

CLI="$(command -v arduino-cli || true)"
[ -n "$CLI" ] || CLI="/Applications/Arduino IDE.app/Contents/Resources/app/lib/backend/resources/arduino-cli"
[ -x "$CLI" ] || { echo "arduino-cli não encontrado. Instale a IDE Arduino ou rode: brew install arduino-cli" >&2; exit 1; }

porta() {
  if [ -n "${PORTA:-}" ]; then echo "$PORTA"; return; fi
  local lista=()
  for p in /dev/cu.usbmodem*; do [ -e "$p" ] && lista+=("$p"); done
  case ${#lista[@]} in
    1) echo "${lista[0]}" ;;
    0) echo "Placa não encontrada. Segure o botão 0, aperte RST, solte o 0 e tente de novo." >&2; return 1 ;;
    *) echo "Mais de uma porta USB: ${lista[*]}. Escolha com PORTA=..." >&2; return 1 ;;
  esac
}

compilar() {
  [ -f "$RAIZ/config.h" ] || { echo "Falta o config.h. Rode: cp _config.h config.h e preencha o Wi-Fi." >&2; exit 1; }
  mkdir -p "$SKETCH"
  rsync -a --delete --include='*.ino' --include='*.h' --exclude='*' "$RAIZ/" "$SKETCH/"
  # Troca o caminho da cópia pelo do original, para os erros abrirem o arquivo certo.
  "$CLI" compile -j 0 -b "$FQBN" --build-path "$SAIDA" "$SKETCH" 2>&1 | sed "s|$SKETCH/|$RAIZ/|g"
}

case "${1:-}" in
  compilar) compilar ;;
  gravar)
    p="$(porta)"
    compilar
    "$CLI" upload -b "$FQBN" -p "$p" --input-dir "$SAIDA" "$SKETCH"
    ;;
  monitor)
    p="$(porta)"
    if [ -n "${2:-}" ]; then
      # Mantém a entrada aberta só pelo tempo pedido.
      sleep "$2" | "$CLI" monitor -p "$p" -c baudrate=115200 &
      m=$!
      sleep "$2"
      kill "$m" 2>/dev/null || true
      wait "$m" 2>/dev/null || true
    else
      exec "$CLI" monitor -p "$p" -c baudrate=115200
    fi
    ;;
  portas) "$CLI" board list ;;
  *) sed -n '2,7s/^# \{0,1\}//p' "$0"; exit 1 ;;
esac
