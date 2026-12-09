# Documentação do Template Zabbix 7.4 — SmartGen HGM7120N

## 1. Arquitetura de Coleta
* **Nome do Template:** `SmartGen HGM7120N Modbus TCP`
* **Grupo:** `Templates/Power`
* **Estratégia:** **Master Item + Dependent Items**
  * Um único item mestre (`coleta_hgm7120n.py[{HOST.CONN},{$SMARTGEN.PORT},{$SMARTGEN.SLAVE_ID}]`) executa a cada `30s` e retorna um objeto JSON consolidado.
  * Todos os **32 itens dependentes** extraem seus valores instantaneamente via `JSONPath` sem abrir novas conexões TCP no controlador.
  * O item mestre possui histórico e tendências desabilitados (`0`) para não consumir espaço em banco de dados.

---

## 2. Macros Configuráveis (Variáveis do Template)
As macros abaixo podem ser ajustadas globalmente no template ou sobrescritas individualmente em cada host:

| Macro | Valor Padrão | Descrição e Finalidade |
| :--- | :--- | :--- |
| **`{$SMARTGEN.PORT}`** | `502` | Porta TCP Modbus do controlador SmartGen. |
| **`{$SMARTGEN.SLAVE_ID}`** | `1` | Endereço Unit ID / Slave ID Modbus configurado no controlador. |
| **`{$SMARTGEN.BAT.MIN}`** | `11.8` | Tensão mínima (Volts) para alerta de bateria fraca em sistema **12V DC**. |
| **`{$SMARTGEN.TEMP.WARN}`** | `92` | Temperatura máxima (°C) da água de arrefecimento antes de disparar alerta. |
| **`{$SMARTGEN.OIL.MIN}`** | `150` | Pressão mínima de óleo (kPa) exigida enquanto o motor estiver rodando (`> 400 RPM`). |

---

## 3. Catálogo Completo de Itens Coletados

### A. Controle, Comunicação e Alarmes
| Nome do Item | Chave (`Key`) | Tipo | JSONPath | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| **SmartGen: Coleta Bruta JSON** | `coleta_hgm7120n.py[...]` | Text (Master) | — | Executa o script externo e captura o JSON completo. |
| **SmartGen: Status Comunicação Modbus** | `smartgen.status` | Unsigned | `$.status` | `1` = Online / Leitura OK; `0` = Falha de conexão TCP/Modbus. |
| **SmartGen: Modo de Operação** | `smartgen.operacao.modo` | Unsigned | `$.operacao.modo_codigo` | `1`=Stop, `2`=Manual, `3`=Auto, `4`=Teste. |
| **SmartGen: Gerador em Operação** | `smartgen.operacao.rodando` | Unsigned | `$.operacao.gerador_rodando` | `1` = Motor em funcionamento (`RPM > 400`); `0` = Parado. |
| **SmartGen: Alarme Crítico (Shutdown)** | `smartgen.operacao.alarme_shutdown` | Unsigned | `$.operacao.alarme_desligamento` | `1` = Falha crítica bloqueante ativa no painel. |
| **SmartGen: Alarme de Aviso (Warning)** | `smartgen.operacao.alarme_warning` | Unsigned | `$.operacao.alarme_aviso` | `1` = Alerta preventivo ativo no painel. |
| **SmartGen: Versão de Firmware** | `smartgen.identificacao.firmware` | Character | `$.identificacao.firmware` | Versão do firmware gravado no controlador (ex: `46.13.25`). |

### B. Entrada — Rede Elétrica (Concessionária / Mains)
| Nome do Item | Chave (`Key`) | Unidade | JSONPath | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| **Rede Elétrica: Tensão Fase A (L1-N)** | `smartgen.rede.tensao_fase_a` | V | `$.rede_eletrica.tensao_fase_a_v` | Tensão fase-neutro L1 da concessionária. |
| **Rede Elétrica: Tensão Fase B (L2-N)** | `smartgen.rede.tensao_fase_b` | V | `$.rede_eletrica.tensao_fase_b_v` | Tensão fase-neutro L2 da concessionária. |
| **Rede Elétrica: Tensão Fase C (L3-N)** | `smartgen.rede.tensao_fase_c` | V | `$.rede_eletrica.tensao_fase_c_v` | Tensão fase-neutro L3 da concessionária. |
| **Rede Elétrica: Tensão Linha A-B (L1-2)** | `smartgen.rede.tensao_linha_ab` | V | `$.rede_eletrica.tensao_linha_ab_v` | Tensão entre fases L1 e L2 da concessionária. |
| **Rede Elétrica: Tensão Linha B-C (L2-3)** | `smartgen.rede.tensao_linha_bc` | V | `$.rede_eletrica.tensao_linha_bc_v` | Tensão entre fases L2 e L3 da concessionária. |
| **Rede Elétrica: Tensão Linha C-A (L3-1)** | `smartgen.rede.tensao_linha_ca` | V | `$.rede_eletrica.tensao_linha_ca_v` | Tensão entre fases L3 e L1 da concessionária. |
| **Rede Elétrica: Frequência** | `smartgen.rede.frequencia` | Hz | `$.rede_eletrica.frequencia_hz` | Frequência da rede elétrica da concessionária. |

### C. Saída — Gerador (Tensões, Correntes, Potência e Energia)
| Nome do Item | Chave (`Key`) | Unidade | JSONPath | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| **Gerador: Tensão Fase A (GEN L1)** | `smartgen.gerador.tensao_fase_a` | V | `$.gerador.tensao_fase_a_v` | Tensão fase-neutro L1 gerada na saída. |
| **Gerador: Tensão Fase B (GEN L2)** | `smartgen.gerador.tensao_fase_b` | V | `$.gerador.tensao_fase_b_v` | Tensão fase-neutro L2 gerada na saída. |
| **Gerador: Tensão Fase C (GEN L3)** | `smartgen.gerador.tensao_fase_c` | V | `$.gerador.tensao_fase_c_v` | Tensão fase-neutro L3 gerada na saída. |
| **Gerador: Tensão Linha A-B (GEN L1-2)** | `smartgen.gerador.tensao_linha_ab` | V | `$.gerador.tensao_linha_ab_v` | Tensão entre fases L1-L2 produzida pelo gerador. |
| **Gerador: Tensão Linha B-C (GEN L2-3)** | `smartgen.gerador.tensao_linha_bc` | V | `$.gerador.tensao_linha_bc_v` | Tensão entre fases L2-L3 produzida pelo gerador. |
| **Gerador: Tensão Linha C-A (GEN L3-1)** | `smartgen.gerador.tensao_linha_ca` | V | `$.gerador.tensao_linha_ca_v` | Tensão entre fases L3-L1 produzida pelo gerador. |
| **Gerador: Frequência** | `smartgen.gerador.frequencia` | Hz | `$.gerador.frequencia_hz` | Frequência elétrica de saída do alternador (nominal `60.0 Hz`). |
| **Gerador: Corrente Fase A (L1)** | `smartgen.gerador.corrente_a` | A | `$.gerador.corrente_fase_a_a` | Corrente elétrica drenada pela carga na Fase A. |
| **Gerador: Corrente Fase B (L2)** | `smartgen.gerador.corrente_b` | A | `$.gerador.corrente_fase_b_a` | Corrente elétrica drenada pela carga na Fase B. |
| **Gerador: Corrente Fase C (L3)** | `smartgen.gerador.corrente_c` | A | `$.gerador.corrente_fase_c_a` | Corrente elétrica drenada pela carga na Fase C. |
| **Gerador: Potência Ativa Total** | `smartgen.gerador.potencia_ativa_total` | kW | `$.gerador.potencia_ativa_total_kw` | Potência real total fornecida à carga (kW). |
| **Gerador: Potência Aparente Total** | `smartgen.gerador.potencia_aparente_total` | kVA | `$.gerador.potencia_aparente_total_kva` | Potência aparente total fornecida à carga (kVA). |
| **Gerador: Fator de Potência Total** | `smartgen.gerador.fator_potencia` | — | `$.gerador.fator_potencia_total` | Fator de potência trifásico médio (`0.00` a `1.00`). |
| **Gerador: Energia Ativa Acumulada** | `smartgen.gerador.energia_kwh` | kWh | `$.gerador.energia_ativa_kwh` | Totalizador acumulado de energia gerada. |

### D. Motor Diesel, Bateria 12V e Contadores
| Nome do Item | Chave (`Key`) | Unidade | JSONPath | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| **Motor: Rotação (RPM)** | `smartgen.motor.rpm` | rpm | `$.motor.rotacao_rpm` | Velocidade angular do motor (nominal `1800 rpm`). |
| **Motor: Tensão da Bateria (12V)** | `smartgen.motor.bateria_v` | V | `$.motor.bateria_tensao_v` | Tensão do banco de baterias de partida (`12V` nominal). |
| **Motor: Tensão Alternador Carga (D+)** | `smartgen.motor.alternador_v` | V | `$.motor.alternador_carga_v` | Tensão gerada pelo alternador do motor durante funcionamento. |
| **Motor: Temperatura da Água** | `smartgen.motor.temp_agua` | °C | `$.motor.temperatura_agua_c` | Temperatura do líquido de arrefecimento do motor. |
| **Motor: Pressão do Óleo** | `smartgen.motor.pressao_oleo` | kPa | `$.motor.pressao_oleo_kpa` | Pressão do óleo lubrificante (`0` quando parado). |
| **Motor: Nível de Combustível** | `smartgen.motor.combustivel` | % | `$.motor.nivel_combustivel_pct` | Percentual do tanque (`0` até instalação da boia física). |
| **Motor: Horímetro Total (Horas)** | `smartgen.motor.horimetro` | h | `$.motor.horimetro_total_horas` | Total acumulado de horas trabalhadas em formato decimal. |
| **Motor: Número Total de Partidas** | `smartgen.motor.partidas` | — | `$.motor.numero_partidas` | Contador cumulativo de partidas realizadas. |

---

## 4. Triggers (Alertas Configurados)
| Severidade | Nome da Trigger | Condição de Disparo |
| :--- | :--- | :--- |
| **Disaster** | `ALARME CRÍTICO DE DESLIGAMENTO (Shutdown ativo)` | `smartgen.operacao.alarme_shutdown = 1` |
| **Disaster** | `Pressão do óleo baixa com motor em operação` | `smartgen.operacao.rodando = 1` e `pressao_oleo < {$SMARTGEN.OIL.MIN}` |
| **High** | `Falha de comunicação Modbus TCP com o controlador` | `smartgen.status = 0` |
| **High** | `Controlador fora do modo Automático` | `smartgen.operacao.modo <> 3` |
| **High** | `Motogerador em funcionamento assumindo carga` | `smartgen.operacao.rodando = 1` |
| **High** | `Queda de tensão na concessionária` | `smartgen.rede.tensao_fase_a < 90` |
| **High** | `Tensão da bateria baixa` | `smartgen.motor.bateria_v < {$SMARTGEN.BAT.MIN}` |
| **High** | `Temperatura da água elevada` | `smartgen.motor.temp_agua > {$SMARTGEN.TEMP.WARN}` |
| **Warning** | `Alarme de Aviso (Warning) ativo no controlador` | `smartgen.operacao.alarme_warning = 1` |

---

## 5. Dashboard Nativo Incluído (`Motogerador SmartGen HGM7120N - Visão Geral`)
O template cria automaticamente na aba **Dashboards** do host os seguintes painéis:
1. **Entrada: Tensões da Rede Elétrica (L1, L2, L3):** Gráfico comparativo das três fases da concessionária.
2. **Saída: Tensões do Gerador (GEN L1, L2, L3):** Gráfico comparativo das três fases geradas na saída.
3. **Saída: Correntes do Gerador por Fase (Amperes):** Consumo em Amperes por fase (`L1, L2, L3`).
4. **Saída: Potência Ativa (kW) e Aparente (kVA):** Acompanhamento da carga total entregue.
5. **Sistema DC: Tensão da Bateria (12V) e Alternador D+:** Monitoramento da flutuação da bateria e carregamento em operação.
6. **Motor: Temperatura da Água (°C) e Rotação (RPM):** Gráfico de eixo duplo correlacionando rotação e aquecimento térmico.
7. **Cartões de Status Rápido:** Modo de Operação atual, Rotação (RPM), Horímetro Total e Total de Partidas.