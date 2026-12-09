# Documentação Técnica do Script — `coleta_hgm7120n.py`

## 1. Compatibilidade e Identificação
* **Script:** `/usr/lib/zabbix/externalscripts/coleta_hgm7120n.py`
* **Controlador Validado:** SmartGen HGM7120N (ID interno `7100`)
* **Firmware Validado:** `V46.13.25`
* **Protocolo:** Modbus TCP/IP (`MBAP`, porta `502/tcp`, Slave ID `1`, endereçamento **Base 0**)
* **Função Modbus:** Exclusivamente `Function Code 0x03` (*Read Holding Registers*), dividido em 3 blocos contíguos (`0–49`, `50–134` e `135–224`) para minimizar latência e evitar bloqueios na interface Ethernet do controlador.

---

## 2. Mapa Final Validado em Operação (Parado + Carga Plena)

### Bloco 0: Modos de Operação, Estados e Alarmes (`Regs 0` a `49`)
| Endereço | Parâmetro | Tipo / Decodificação | Observação |
| :--- | :--- | :--- | :--- |
| **`Reg 0`** | Palavra de Modo | `UINT16` (Bitmask) | Bit 8 (`256`): Teste \| Bit 9 (`512`): **Auto** \| Bit 10 (`1024`): Manual \| Bit 11 (`2048`): Stop |
| **`Regs 3–15`** | Alarmes Shutdown | `UINT16` (Bitmask) | Qualquer bit `> 0` indica parada crítica ativa |
| **`Regs 16–25`** | Alarmes Warning | `UINT16` (Bitmask) | Qualquer bit `> 0` indica aviso preventivo ativo |
| **`Reg 34`** | Entradas Digitais | `UINT16` (Bitmask) | Máscara de bits das entradas digitais físicas e status |
| **`Reg 35`** | Saídas a Relé | `UINT16` (Bitmask) | Máscara de bits dos relés físicos (partida, combustível, transferência) |
| **`Reg 43`** | Estado da Máquina | `UINT16` (Enum) | `3` = Em Espera (*Standby*) \| `28` = Gerador em Operação com Carga (*Run*) |

### Bloco 1: Grandezas Elétricas — Rede e Gerador (`Regs 55` a `130`)
| Endereço | Parâmetro | Escala | Unidade | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| **`Regs 55–57`** | Rede `L1-2`, `L2-3`, `L3-1` | `1x` | V | Tensão de linha (fase-fase) da concessionária |
| **`Regs 58–60`** | Rede `L1`, `L2`, `L3` | `1x` | V | Tensão de fase (fase-neutro) da concessionária |
| **`Reg 64`** | Rede `F` (Frequência) | `÷ 10` | Hz | Frequência da concessionária |
| **`Regs 75–77`** | Gerador `GEN L1-2`, `L2-3`, `L3-1` | `1x` | V | Tensão de linha (fase-fase) produzida pelo gerador |
| **`Regs 78–80`** | Gerador `GEN L1`, `L2`, `L3` | `1x` | V | Tensão de fase (fase-neutro) produzida pelo gerador |
| **`Reg 84`** | Gerador `F` (Frequência) | `÷ 10` | Hz | Frequência elétrica de saída do gerador |
| **`Regs 95–97`** | Gerador `L1`, `L2`, `L3 Current` | `÷ 10` | A | Corrente de saída por fase |
| **`Regs 103, 105, 107`** | Gerador `L1`, `L2`, `L3 Active Power` | `÷ 10` (`INT16`) | kW | Potência ativa individual por fase |
| **`Reg 109`** | Gerador `Total Active Power` | `÷ 10` (`INT16`) | kW | Potência ativa total trifásica |
| **`Reg 117`** | Gerador `Total Reactive Power` | `÷ 10` (`INT16`) | kvar | Potência reativa total trifásica |
| **`Reg 125`** | Gerador `Apparent Power` | `÷ 10` (`UINT16`) | kVA | Potência aparente total trifásica |
| **`Reg 130`** | Gerador `PF` | `÷ 100` (`INT16`) | PF | Fator de potência médio |

### Bloco 2: Motor, Bateria 12V, Sensores e Totalizadores (`Regs 141` a `220`)
| Endereço | Parâmetro | Escala | Unidade | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| **`Reg 141`** | `RPM` | `1x` | rpm | Rotação do motor (`0` parado; `~1806` em operação) |
| **`Reg 142`** | `Battery Voltage` | `÷ 10` | V | Tensão do banco 12V (`13.7V` flutuação; `14.2V` carregando) |
| **`Reg 143`** | `D+ voltage` | `÷ 10` | V | Tensão do alternador de carga do motor (`13.5V` em operação) |
| **`Reg 149`** | `Water temperature` | `1x` (`INT16`) | °C | Temperatura do líquido de arrefecimento |
| **`Reg 151`** | `Oil Pressure` | `1x` | kPa | Pressão do óleo lubrificante (`0` parado; `~403 kPa` em operação) |
| **`Reg 153`** | `Level` (Combustível) | `1x` | % | Retorna `65535` sem boia instalada (tratado como `0` pelo script) |
| **`Regs 198–199`** | `Total Run Time` (Horas) | `UINT32` (`1x`) | h | Parte inteira das horas de operação |
| **`Reg 200`** | `Total Run Time` (Minutos) | `1x` | min | Fração de minutos (`0` a `59`) |
| **`Reg 201`** | `Total Run Time` (Segundos) | `1x` | s | Fração de segundos (`0` a `59`) |
| **`Reg 202`** | `Total Starts` | `1x` | Qtd | Contador total de partidas realizadas |
| **`Reg 203`** | `Gen kWh` | `÷ 10` | kWh | Energia ativa acumulada gerada |
| **`Reg 207`** | `Gen kVAh` | `÷ 10` | kVAh | Energia aparente acumulada gerada |
| **`Reg 217`** | ID do Modelo | `1x` | — | `7100` (Família HGM7100N) |
| **`Regs 218–220`** | Versão Firmware | `1x` | — | `46.13.25` |

---

## 3. Manutenção e Upgrade Futuro (Boia de Combustível)
Quando o sensor físico de nível de combustível for instalado e habilitado no controlador via software **SmartGen PC Config**, o registrador `153` passará a enviar automaticamente o percentual (`0` a `100`). Nenhuma alteração de código será necessária no script `coleta_hgm7120n.py`.