# Pesquisas técnicas (respostas do pesquisador)

Nada daqui está aplicado: conferir no código antes de usar.

## 23/12/2026 — Trocar o clima do mapa na hora (trovoada que continua depois do epílogo)
- **Confirmado no pret:** o comando de script 181 (`flash_effect`) chama `LocalFieldData_SetWeatherType(dados, 12)` e
  `WeatherManager_ChangeWeather(fieldSystem->unk4->weatherManager, clima)`. Clima 0 = tempo limpo.
- **Provável, sem teste:** hook em `ScrCmd_FlashEffect` que usa 0 no lugar de 12 quando uma variável temporária tiver um
  valor combinado. Esperar a transição acabar antes de outra troca (há um assert).
- **Para a chuva não voltar ao recarregar o mapa:** `Fsys_GetWeather_HandleDiamondDust` (`0x0203BBB4`, já no `rom.ld`)
  relê o cabeçalho; devolver 0 nos mapas 32 e 90 com a flag do epílogo ligada. Se a cena já teleporta o jogador, só este
  passo pode bastar.
- **Falta:** os endereços das duas funções do comando 181 na HeartGold EUA (sair do desmonte).
- No projeto: `data/scr_seq/scr_seq_0146.s` (uso do `flash_effect`), `armips/asm/hollowtide_cabecalhos.s` (chuva).
- Fontes (pret/pokeheartgold): `src/scrcmd_c.c`, `src/field/weather_manager.c`, `src/field_warp_tasks.c`,
  `include/field_system.h`.
- **Caminho mais simples, sem hook** (guia "Setting the Weather From a Script", de RefinedPlat,
  https://ds-pokemon-hacking.github.io/docs/generation-iv/guides/pt_hgss-script_weather/): na HeartGold EUA, o 0x0C usado
  pelo Flash fica em `0x020436D4`. O script escreve ali o clima desejado (0 = limpo) com o comando de depuração
  `AdrsValueSet`, roda o `flash_effect` e devolve 0x0C. Limites do guia: nunca em script de nível durante o carregamento
  do mapa (trava no DS real) e o endereço muda se o arm9 mudar de tamanho.
- **Endereço conferido (23/12):** em `0x020436D4` está `0C 21` tanto na HeartGold EUA original quanto na nossa ROM, e o
  hg-engine tem os macros `AdrsValueSet` e `flash_effect` (`asm/include/scriptmacros.inc`). Falta testar no jogo.
- **Usado (23/12):** outro caminho, sem escrever em código em execução: comando novo + gancho no leitor do clima (DECISOES,
  23/12, "A trovoada para").
