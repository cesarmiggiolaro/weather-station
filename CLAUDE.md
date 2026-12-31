# Estação meteorológica (ESP32-S2)

Responda em português. Peças, ligações e configuração estão no `README.md`.

## Placa
- LOLIN S2 Mini, FQBN `esp32:esp32:lolin_s2_mini:PartitionScheme=no_ota`.
- Mantenha `no_ota`: na partição padrão o programa ocupa 98% do espaço.
- Bibliotecas: LovyanGFX (1.2.28+) e ArduinoJson 7. Core esp32 3.x.

## Comandos
- `./esp.sh compilar`: compila (cerca de 30 s ou mais na primeira vez).
- `./esp.sh gravar`: compila e grava.
- `./esp.sh monitor 30`: lê o serial por 30 s. Sempre passe os segundos; sem eles, não termina.

## Fluxo
1. Trabalhe numa branch, nunca direto na `main`.
2. Compile depois de cada mudança.
3. Peça o ok do usuário antes de gravar na placa e antes do push.
4. Antes de gravar, lembre o usuário de desligar a chave da bateria: com ela ligada, o USB e o HT7333 alimentam o mesmo 3V3.
5. Depois de gravar, confira o monitor serial.

Porta sumiu (deep sleep)? Peça para segurar o botão 0, apertar RST e soltar o 0. Porta ocupada? Feche o monitor serial da IDE Arduino.

## Cuidados
- O repositório é público. `config.h` tem a senha do Wi-Fi: nunca faça commit dele nem mostre o conteúdo.
- Não altere o `config.h` sem pedir. Ajuste novo ganha um valor padrão com `#ifndef` no `.ino`, para configs antigos continuarem compilando.
- `build/` tem uma cópia do `config.h` e fica fora do Git. Edite os arquivos da raiz, nunca os de `build/`.
- `fontes.h` e `fontes_noite.h` são gerados e grandes: não leia inteiros nem edite. O segundo sai de `ferramentas/gerar_fontes_noite.py`.
