// Medidor de bateria MAX17048 (módulo "fuel gauge"), lido direto pelo I2C, sem bibliotecas extras.
// Ele acompanha a célula o tempo todo e calcula a carga restante sozinho, sem divisor de resistores.
#pragma once
#include <Wire.h>
#include <math.h>

class MedidorBateria {
 public:
  static const uint8_t ENDERECO = 0x36;

  // Procura o módulo (o Wire já tem que estar iniciado). Devolve true se ele respondeu.
  bool iniciar() {
    uint16_t versao = 0;
    _ok = ler16(0x08, versao);
    if (_ok) Serial.printf("MAX17048: versão 0x%04X, %.3f V, %.1f %%\n", versao, tensao(), porcentagem());
    return _ok;
  }

  bool presente() const { return _ok; }

  // Tensão da célula em volts (NAN se não conseguiu ler).
  float tensao() {
    uint16_t v;
    if (!_ok || !ler16(0x02, v)) return NAN;
    return v * 78.125e-6f;                 // 78,125 µV por unidade
  }

  // Carga restante calculada pelo chip, 0 a 100 % (NAN se não conseguiu ler).
  float porcentagem() {
    uint16_t s;
    if (!_ok || !ler16(0x04, s)) return NAN;
    float p = s / 256.0f;                  // byte alto = %, byte baixo = 1/256 %
    return p > 100.0f ? 100.0f : p;
  }

  // Velocidade de carga (+) ou descarga (−) em % por hora (NAN se não conseguiu ler).
  float taxa() {
    uint16_t c;
    if (!_ok || !ler16(0x16, c)) return NAN;
    return (int16_t)c * 0.208f;
  }

 private:
  bool _ok = false;

  static bool ler16(uint8_t reg, uint16_t& valor) {
    Wire.beginTransmission(ENDERECO);
    Wire.write(reg);
    if (Wire.endTransmission(false) != 0) return false;
    if (Wire.requestFrom(ENDERECO, (size_t)2) != 2) return false;
    uint16_t alto = (uint8_t)Wire.read();
    uint16_t baixo = (uint8_t)Wire.read();
    valor = (alto << 8) | baixo;           // o MAX17048 manda o byte mais significativo primeiro
    return true;
  }
};
