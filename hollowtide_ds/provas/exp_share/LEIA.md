# Prova (só QA): Exp. Share coletivo

Nunca entra numa entrega. O PC do quarto monta a equipe de teste do `tools/hollowtide_ds/qa_exp_share.py`:

- 1º uso (equipe vazia): Tyranitar Lv60 com Crunch no 1º golpe (equipe de 1);
- usos seguintes: espera 20 quadros e lê o modo de um `setvar VAR_SPECIAL_x8004, 3333` que o robô troca na RAM
  (como a `provas/visual` faz com o warp):
  - outro valor (3333): completa a equipe de 6 (Garchomp Lv50 segurando o Exp. Share, Earthquake no 1º golpe;
    Caterpie Lv6, que aprende Bug Bite no 9 e evolui no 7; ovo de Togepi; Pikachu Lv100; Magikarp Lv10);
  - 1: batalha selvagem `wild_battle 1111, 77` (o robô troca espécie e nível);
  - 2: batalha de treinador `trainer_battle 2222` (o robô troca o número do treinador; o teste usa o Kai, 485).

`bash tools/hollowtide_ds/build.sh ROM HG_ENGINE hollowtide_ds/patches/content hollowtide_ds/provas/exp_share`
