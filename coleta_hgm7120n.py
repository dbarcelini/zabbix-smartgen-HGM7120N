#!/usr/bin/env python3
# ==============================================================================
# SCRIPT DE COLETA MODBUS TCP - CONTROLADOR DE MOTOGERADOR SMARTGEN
# ==============================================================================
# Modelo Validado : SmartGen HGM7120N (Série HGM7100N V2 - ID Interno: 7100)
# Firmware Validado: V46.13.25 (Arquitetura unificada via Holding Registers 0x03)
# Sistema Bateria  : 12V DC (Alertas calibrados para banco de 12V)
# Validação Visual : 100% validado parado e em carga plena (1806 RPM / 26.7 kVA)
# Dependências     : Python 3.9+ e pacote 'python3-pymodbus' (v3.8.6+ via apt)
# Uso no Zabbix    : External Check -> coleta_hgm7120n.py[{HOST.CONN},502,1]
# ==============================================================================

import sys
import json
import struct
import warnings
from pymodbus.client import ModbusTcpClient

warnings.filterwarnings("ignore")


def to_int16(val: int) -> int:
    """Converte UINT16 (0..65535) para INT16 (-32768..32767) para valores com sinal."""
    return struct.unpack('>h', struct.pack('>H', val))[0]


def to_uint32(high_word: int, low_word: int) -> int:
    """Combina dois registradores de 16 bits (Big-Endian) em um inteiro UINT32."""
    return (high_word << 16) | low_word


def tratar_sensor(val: int, usar_int16: bool = False, valor_desconectado=0):
    """Converte sentinelas de sensor desconectado (32766, 32767, 65535) para 0."""
    if val in (32766, 32767, 65535):
        return valor_desconectado
    return to_int16(val) if usar_int16 else val


def coletar_dados_hgm7120n(host: str, port: int = 502, slave_id: int = 1) -> dict:
    client = ModbusTcpClient(host=host, port=port, timeout=3)

    if not client.connect():
        return {"status": 0, "erro": f"Falha de conexao TCP com {host}:{port}"}

    try:
        # Bloco 0 (0 a 49): Modos, ATS, Alarmes, Entradas Digitais e Relés
        b0 = client.read_holding_registers(address=0, count=50, slave=slave_id)
        # Bloco 1 (50 a 134): Rede Elétrica, Gerador, Correntes, Potências e FP
        b1 = client.read_holding_registers(address=50, count=85, slave=slave_id)
        # Bloco 2 (135 a 224): RPM, Bateria, Sensores, Horímetro, Partidas e Energia
        b2 = client.read_holding_registers(address=135, count=90, slave=slave_id)

        if b0.isError() or b1.isError() or b2.isError():
            return {"status": 0, "erro": "Erro Modbus ao ler blocos de registradores"}

        r0 = b0.registers  # Base 0
        r1 = b1.registers  # Base 50
        r2 = b2.registers  # Base 135

        # Decodificação do Modo de Operação (Reg 0)
        reg0 = r0[0]
        modo_teste  = (reg0 >> 8)  & 1
        modo_auto   = (reg0 >> 9)  & 1
        modo_manual = (reg0 >> 10) & 1
        modo_stop   = (reg0 >> 11) & 1

        if modo_auto:
            modo_texto, modo_codigo = "Auto", 3
        elif modo_manual:
            modo_texto, modo_codigo = "Manual", 2
        elif modo_stop:
            modo_texto, modo_codigo = "Stop", 1
        elif modo_teste:
            modo_texto, modo_codigo = "Teste", 4
        else:
            modo_texto, modo_codigo = f"Desconhecido({reg0})", 0

        # Alarmes Ativos (Regs 3..15 = Shutdown | Regs 16..25 = Warning)
        alarme_desligamento = 1 if any(r0[3:16]) else 0
        alarme_aviso        = 1 if any(r0[16:26]) else 0

        # Estado de Funcionamento / Carga (Reg 43: 3=Espera, 28=Em Operação/Carga)
        estado_codigo = r0[43]
        gerador_em_operacao = 1 if r2[6] > 400 else 0  # Reg 141 (RPM > 400)

        # Grandezas do Motor (Bloco 2 - Base 135)
        rotacao_rpm         = r2[6]                     # Reg 141: 1806 RPM
        tensao_bateria_v    = round(r2[7] / 10.0, 1)    # Reg 142: 142 -> 14.2V
        tensao_alternador_v = round(r2[8] / 10.0, 1)    # Reg 143: 135 -> 13.5V
        temp_agua_c         = tratar_sensor(r2[14], usar_int16=True)   # Reg 149: 82°C
        pressao_oleo_kpa    = tratar_sensor(r2[16], usar_int16=False)  # Reg 151: 403 kPa
        nivel_comb_pct      = tratar_sensor(r2[18], usar_int16=False)  # Reg 153: 0 (sem sensor)

        # Contadores e Energia Acumulada (Bloco 2 - Base 135)
        horimetro_horas     = to_uint32(r2[63], r2[64]) # Regs 198-199
        horimetro_minutos   = r2[65]                    # Reg 200
        horimetro_segundos  = r2[66]                    # Reg 201
        horimetro_decimal   = round(horimetro_horas + (horimetro_minutos / 60.0), 2)
        numero_partidas     = r2[67]                    # Reg 202
        energia_ativa_kwh   = round(r2[68] / 10.0, 1)   # Reg 203
        energia_aparente_kvah = round(r2[72] / 10.0, 1) # Reg 207

        dados = {
            "status": 1,
            "identificacao": {
                "modelo_id": r2[82],                       # Reg 217: 7100
                "firmware": f"{r2[83]}.{r2[84]}.{r2[85]}", # Regs 218-220: 46.13.25
                "slave_id": slave_id
            },
            "operacao": {
                "modo_texto": modo_texto,
                "modo_codigo": modo_codigo,                # 1=Stop, 2=Manual, 3=Auto, 4=Teste
                "gerador_rodando": gerador_em_operacao,    # 0=Parado, 1=Em Operação
                "alarme_desligamento": alarme_desligamento,# 0=OK, 1=Shutdown Ativo
                "alarme_aviso": alarme_aviso,              # 0=OK, 1=Warning Ativo
                "estado_maquina_codigo": estado_codigo,    # 3=Standby, 28=Em Carga
                "reg34_entradas_raw": r0[34],
                "reg35_reles_raw": r0[35]
            },
            "rede_eletrica": {
                "tensao_linha_ab_v": r1[5],                # Reg 55
                "tensao_linha_bc_v": r1[6],                # Reg 56
                "tensao_linha_ca_v": r1[7],                # Reg 57
                "tensao_fase_a_v": r1[8],                  # Reg 58
                "tensao_fase_b_v": r1[9],                  # Reg 59
                "tensao_fase_c_v": r1[10],                 # Reg 60
                "frequencia_hz": round(r1[14] / 10.0, 1)   # Reg 64
            },
            "gerador": {
                "tensao_linha_ab_v": r1[25],               # Reg 75 (217V)
                "tensao_linha_bc_v": r1[26],               # Reg 76 (214V)
                "tensao_linha_ca_v": r1[27],               # Reg 77 (220V)
                "tensao_fase_a_v": r1[28],                 # Reg 78 (128V)
                "tensao_fase_b_v": r1[29],                 # Reg 79 (123V)
                "tensao_fase_c_v": r1[30],                 # Reg 80 (126V)
                "frequencia_hz": round(r1[34] / 10.0, 1),  # Reg 84 (60.2 Hz)
                "corrente_fase_a_a": round(r1[45] / 10.0, 1), # Reg 95 (80.8 A)
                "corrente_fase_b_a": round(r1[46] / 10.0, 1), # Reg 96 (81.5 A)
                "corrente_fase_c_a": round(r1[47] / 10.0, 1), # Reg 97 (54.7 A)
                "potencia_ativa_a_kw": round(to_int16(r1[53]) / 10.0, 1),    # Reg 103 (9.1 kW)
                "potencia_ativa_b_kw": round(to_int16(r1[55]) / 10.0, 1),    # Reg 105 (9.9 kW)
                "potencia_ativa_c_kw": round(to_int16(r1[57]) / 10.0, 1),    # Reg 107 (6.7 kW)
                "potencia_ativa_total_kw": round(to_int16(r1[59]) / 10.0, 1),# Reg 109 (25.7 kW)
                "potencia_reativa_total_kvar": round(to_int16(r1[67]) / 10.0, 1), # Reg 117 (-5.4 kvar)
                "potencia_aparente_total_kva": round(r1[75] / 10.0, 1),      # Reg 125 (26.7 kVA)
                "fator_potencia_total": round(to_int16(r1[80]) / 100.0, 2),  # Reg 130 (0.96 PF)
                "energia_ativa_kwh": energia_ativa_kwh,                      # Reg 203
                "energia_aparente_kvah": energia_aparente_kvah               # Reg 207
            },
            "motor": {
                "rotacao_rpm": rotacao_rpm,                # Reg 141 (1806 RPM)
                "bateria_tensao_v": tensao_bateria_v,      # Reg 142 (14.2 V)
                "alternador_carga_v": tensao_alternador_v, # Reg 143 (13.5 V)
                "temperatura_agua_c": temp_agua_c,         # Reg 149 (82 °C)
                "pressao_oleo_kpa": pressao_oleo_kpa,      # Reg 151 (403 kPa)
                "nivel_combustivel_pct": nivel_comb_pct,   # Reg 153 (0 até instalar boia)
                "horimetro_horas": horimetro_horas,        # Regs 198-199
                "horimetro_minutos": horimetro_minutos,    # Reg 200
                "horimetro_total_horas": horimetro_decimal,# Horas decimais
                "numero_partidas": numero_partidas         # Reg 202
            }
        }
        return dados

    except Exception as e:
        return {"status": 0, "erro": f"Excecao Modbus: {str(e)}"}
    finally:
        client.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"status": 0, "erro": "Uso: coleta_hgm7120n.py <IP> [PORTA] [SLAVE_ID]"}))
        sys.exit(1)

    ip_alvo = sys.argv[1]
    porta_alvo = int(sys.argv[2]) if len(sys.argv) > 2 else 502
    slave_alvo = int(sys.argv[3]) if len(sys.argv) > 3 else 1

    print(json.dumps(coletar_dados_hgm7120n(ip_alvo, porta_alvo, slave_alvo), indent=2, ensure_ascii=False))
