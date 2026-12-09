# Guia de Instalação e Configuração — Monitoramento SmartGen HGM7120N no Zabbix 7.4

## 1. Pré-requisitos de Rede e Segurança
* **Conectividade:** O Zabbix Proxy (`srv-zabbix-proxyX`) deve alcançar o IP do controlador (`192.168.160.X`) na porta **`502/tcp`** (Modbus TCP).
* **Segurança:** Como o protocolo Modbus TCP não possui autenticação, recomenda-se bloquear qualquer acesso externo à porta `502/tcp` no firewall/roteador, liberando apenas o IP interno do Zabbix Proxy.

---

## 2. Instalação no Zabbix Proxy (Debian 13)

1. **Instale a dependência Python oficial via repositório Debian:**
   ```bash
   apt update && apt install -y python3-pymodbus
   ```
   *Verificação:* Confirme a instalação com `python3 -c "import pymodbus; print(pymodbus.__version__)"` (deve retornar `3.8.6` ou superior).

2. **Verifique o diretório de scripts externos do Zabbix Proxy:**
   ```bash
   grep "^ExternalScripts" /etc/zabbix/zabbix_proxy.conf
   ```
   *(O caminho padrão no Debian é `/usr/lib/zabbix/externalscripts`.)*

3. **Instale o script de coleta e ajuste as permissões:**
   * Salve o arquivo `coleta_hgm7120n.py` em `/usr/lib/zabbix/externalscripts/coleta_hgm7120n.py`.
   * Aplique permissão de execução e propriedade ao usuário `zabbix`:
     ```bash
     chmod +x /usr/lib/zabbix/externalscripts/coleta_hgm7120n.py
     chown zabbix:zabbix /usr/lib/zabbix/externalscripts/coleta_hgm7120n.py
     ```

4. **Valide a execução como usuário `zabbix`:**
   ```bash
   sudo -u zabbix /usr/lib/zabbix/externalscripts/coleta_hgm7120n.py 192.168.160.X 502 1
   ```
   *Verificação:* A saída deve ser um objeto JSON válido começando com `"status": 1`, sem mensagens de erro ou avisos extras no terminal.

---

## 3. Importação do Template no Zabbix 7.4

1. Acesse a interface web do Zabbix 7.4 com usuário administrador.
2. Navegue até **Data collection > Templates** e clique no botão **Import** (canto superior direito).
3. Selecione o arquivo `template_smartgen_hgm7120n.yaml`.
4. Mantenha marcadas as opções de criação/atualização para *Templates*, *Items*, *Triggers*, *Value mappings* e *Template dashboards*, e clique em **Import**.

---

## 4. Cadastro do Host do Motogerador

1. Navegue até **Data collection > Hosts** e clique em **Create host**.
2. Preencha os campos principais:
   * **Host name:** `Motogerador - HGM7120N`
   * **Templates:** Selecione `SmartGen HGM7120N Modbus TCP`
   * **Host groups:** Selecione `Templates/Power` (ou o grupo desejado)
   * **Interfaces:** Clique em **Add > Agent**, preencha **IP address** com `192.168.160.X` e deixe a porta padrão `10050` *(essa interface serve apenas para fornecer o endereço `{HOST.CONN}` ao script externo)*.
   * **Monitored by:** Selecione **Proxy** e escolha `srv-zabbix-proxyX`.
3. *(Opcional)* Na aba **Macros**, ajuste os limiares caso queira alterar os padrões (`{$SMARTGEN.BAT.MIN}` = `11.8`, `{$SMARTGEN.TEMP.WARN}` = `92`, `{$SMARTGEN.OIL.MIN}` = `150`).
4. Clique em **Add** para salvar o host.

---

## 5. Verificação Final
1. Aguarde **30 a 60 segundos** para que o Zabbix Proxy sincronize a configuração e execute a primeira coleta.
2. Acesse **Monitoring > Latest data**, filtre pelo host `Motogerador - HGM7120N` e confirme se todos os itens dependentes estão recebendo valores sem ícones vermelhos de erro.
3. Acesse **Monitoring > Hosts**, clique em **Dashboards** na linha do host `Motogerador - HGM7120N` e valide a exibição dos gráficos de entrada, saída, bateria/alternador e motor.
