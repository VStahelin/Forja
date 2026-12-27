# Versão leve de um modelo pesado: um décimo dos triângulos, relevo na textura

Receita usada no `char_credor_dragao_02` (Medieval Runner Battle, 27/12/2026), feito a partir do `char_credor_dragao_01`: de 67.632 para 6.188 triângulos, com o mesmo esqueleto. O código está em `Assets Libary/generated/projects/medieval-runner/3d/mr_lib/credor_leve.py`.

Serve para modelos feitos de muitos blocos por um gerador em Python. O original fica intacto e o leve ganha um id próprio.

## Passos

1. **Rode o gerador original com um gravador no lugar do kit.** `Gravador` guarda cada bloco (material, junta, centro, rotação, tamanho) e cada junta. Assim o leve herda nomes, hierarquia e pivôs, e os mesmos clipes servem nos dois.
2. **Troque grupos de blocos por uma peça só.** Os ajudantes do gerador são embrulhados: tudo o que `gomo`, `espinho` e `crista` criam ganha uma marca, e no lugar entra um casco.
   - Tronco, pescoço, pernas e cauda: prisma de oito lados.
   - Chifres, dentes, garras, crista e dedos da asa: tubo de quatro lados com poucos anéis.
   - Membrana: folha única, dois triângulos por pano.
3. **Escolha o que continua modelado.** `escolhe` mantém o que muda a silhueta ou aparece de perto (olho, pálpebra, arcada, blocos grandes). O resto vira pintura. Gaste os triângulos na cabeça: aqui ela ficou com perto de 30%.
4. **Tire as faces cobertas.** `limpa` testa 36 pontos por face contra os outros sólidos. Na mesma junta, basta estar dentro. Em junta vizinha, exija folga (2,2 unidades), senão abre buraco quando a peça se move.
5. **Asse o relevo na textura.** De cada pixel sai um raio, de fora para dentro, contra os blocos do original que a peça representa. O pixel recebe a cor da pintura original daquele bloco. Quatro raios vizinhos dão a sombra de contato e o fio claro da borda; a inclinação do bloco atingido clareia ou escurece.
6. **Dê mais pixels ao que aparece de perto.** `uv.rule(parent='Cabeca', density=4)`, com 2 no resto do corpo.

## Cuidados

- Anel de tubo pode torcer quando a orientação muda entre segmentos. Alinhe cada anel com o anterior.
- Faces que só se tocam numa quina reprovam na validação. Devolva a menor face que as une.
- Com milhares de blocos, `check_coplanar=False` no construtor e empacotador `shelf` com itens ordenados por altura.
- A etapa `model` apaga UV e a ligação com a textura. Depois dela, rode `uv`, `texture` e `export`, nesta ordem. A pintura do dragão leva cerca de 2 minutos.
- O exportador GLB não leva mapa normal. O relevo fica só na cor.
- O número de malhas também pesa no jogo. O leve tem 642 malhas, contra 5.636 do original.

## Conferência

Conte triângulos nos dois GLBs, compare juntas e pivôs, e olhe os dois lado a lado de perfil, de frente e de perto. O que se perde: relevo real das escamas na borda do corpo e peças pequenas penduradas.
