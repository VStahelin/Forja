# Relatório para a revisão do Vitor (etapa 9)

Uma tela. Primeiro o veredito, depois o que ele precisa olhar.

```markdown
### <nome na engine> · <estado> · tentativa <n> de 5

**Script (S):** passou | falhou em <IDs> · não rodadas: <IDs e motivo>
**Visual (V):** passou | falhou em <IDs com uma frase cada>
**Medidas:** <tri> tri · <L × A × P> m · <n> materiais · textura <px>
**Assumido:** <D-xx e o valor>
**Renders:** <caminhos: frente, lado, 3/4, cinza, câmera do jogo>
**Na engine:** <caminho do arquivo e da cena de teste>
**Para decidir:** <a pergunta, se houver; senão "aprovar ou reprovar">
```

No loop (etapa 7), mande só a linha das falhas, por exemplo:
`GE-01: 7.412 tri (máx. 6.000) · V-01: quinas do capuz sem bevel`.
