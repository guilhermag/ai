---
schema_version: 1
tipo: ficha
id: plataforma-exemplo-ficha
produto: Plataforma Exemplo
escopo: plataforma-transversal
status: ativa
verificado_em: 2026-12-16
fontes:
  - repo: lib-compartilhada
    ref: "v2.3.0 (9f8e7d6)"
  - repo: plataforma-exemplo
    ref: "3c4d5e6"
  - repo: tela-exemplo-a
    ref: "1a2b3c4 (Tela A)"
  - repo: tela-exemplo-b
    ref: "5d6e7f8 (Tela B)"
relacionados:
  mapas:
    - ../produto-exemplo/mapa.md
    - ../produto-secundario/mapa.md
  anatomias:
    - ../produto-exemplo/anatomia.md
    - ../produto-secundario/anatomia.md
---

# Ficha da plataforma (`lib-compartilhada` + gateway `plataforma-exemplo`)

## Para que serve

Enquanto [`../produto-exemplo/anatomia.md`](../produto-exemplo/anatomia.md) descreve a forma horizontal de cada tela, esta ficha descreve a semântica vertical compartilhada entre os produtos da família: o caminho de um valor desde o campo até o armazenamento do gateway, as regras de datas, dinheiro e ausentes, e as observações que não devem ser misturadas em correções pontuais.

A relação com os produtos é N:M: uma tela ou painel de qualquer produto pode usar a plataforma, e esta ficha pode governar vários mapas. Cada regra possui um identificador estável (`P0`, `D1`, `N1`, `V1`, `O1`, ...), a regra, o mecanismo e a fonte.

## Legenda de evidência

- **`[codigo]`**: o trecho citado foi lido diretamente nas fontes em `fontes`.
- **`[runtime]`**: comportamento garantido pela linguagem, pelo framework ou pelo protocolo.
- **`[a-confirmar]`**: inferência a partir de leitura estática que ainda precisa de confirmação ao vivo.

## Índice de seções

| Seção | Assunto | Quando ler |
|---|---|---|
| 0 | O caminho do valor (`P0`) | Descobrir quem serializa e quem valida o valor |
| 1 | Datas e dinheiro (`D1`–`D2`, `N1`) | Investigar fuso, dia civil e centavos |
| 2 | Ausentes e vazios (`V1`–`V2`) | Distinguir campo omitido, `null` e texto vazio |
| 3 | Observações fora do escopo de correção (`O1`–`O2`) | Evitar intervenções fora do escopo |
| 4 | Limites desta ficha | Saber o que não está coberto |

## Estado de cobertura

| Seção | Estado | Base de evidência |
|---|---|---|
| 0. O caminho do valor (`P0`) | pronta | `lib-compartilhada` (`ClienteDados`, `serializar`) e gateway |
| 1. Datas e dinheiro (`D1`–`D2`, `N1`) | parcial | código do SDK e das telas; efeito ao vivo `[a-confirmar]` em `D2` |
| 2. Ausentes e vazios (`V1`–`V2`) | pronta | `ClienteDados.salvar`, `ClienteDados.obter` e `[runtime]` |
| 3. Observações fora do escopo (`O1`–`O2`) | parcial | código do gateway e do SDK |
| 4. Limites desta ficha | pronta | delimitação de escopo |

## 0. O caminho do valor

```text
campo da tela -> EstadoTela.rascunho -> ClienteDados (serializa pelo esquema) -> JSON -> gateway plataforma-exemplo (valida) -> armazenamento
```

Cada etapa tem um único responsável; um defeito de formato quase sempre nasce na primeira etapa que conhece o tipo do campo.

| Etapa | Responsável | O que faz | Fonte |
|---|---|---|---|
| Serialização | SDK | Converte cada campo conforme o `formato` declarado no esquema gerado | `lib-compartilhada` (`ClienteDados.salvar`, `serializar`) |
| Transporte | SDK | Envia JSON com `Content-Type: application/json` e cabeçalho de versão do esquema | `lib-compartilhada` (`transporte.ts`) |
| Validação | Gateway | Confere o corpo contra o esquema publicado e responde 422 com erros por campo | `plataforma-exemplo` (`validador_esquema.go`) |
| Persistência | Gateway | Grava o documento validado e devolve a versão confirmada | `plataforma-exemplo` (`repositorio.go`) |

**P0. Regra geral.** Se o gateway rejeita ou grava um valor em formato inesperado, confira primeiro o `formato` do campo em `<tela>.esquema.ts`: o SDK serializa a partir dele e o gateway apenas valida. Código manual que monta o corpo JSON por conta própria, fora de `ClienteDados`, perde essa garantia. Exceção em `D2`. `[codigo]`

## 1. Datas e dinheiro

**D1. Campo só-data viaja como dia civil, sem fuso.** O formato `dia-civil` serializa como `AAAA-MM-DD`; o formato `instante` serializa como ISO 8601 em UTC. O componente `lc-campo-data` devolve um `Date` local; se o esquema declarar `instante` para um campo que deveria ser só-data, um usuário a oeste de UTC grava o dia anterior. `[codigo]` (`lib-compartilhada` `serializar.ts`, `datas.paraDiaCivil`; esquemas das telas)

> O `formato` declarado no esquema decide a serialização; o tipo do valor em memória não basta para saber como ele será gravado.

**D2. Exibição de instantes é responsabilidade da vista.**

- O gateway sempre devolve instantes em UTC; a vista precisa formatar com `datas.formatarLocal(valor, fuso)`. `[codigo]` (`lib-compartilhada` `datas.ts`)
- `new Date(texto).toLocaleString()` usa o fuso do navegador, que pode diferir do fuso configurado para o usuário. `[runtime]`
- Instantes próximos a mudança de horário de verão podem exibir hora duplicada ou ausente; o tratamento em execução permanece `[a-confirmar]`.
- O fuso usado é o da preferência do usuário (`perfil.fuso`), lida uma vez na montagem; trocar a preferência só tem efeito após recarregar a tela. `[codigo]` (`Tela A.acoes.ts`)

**N1. Dinheiro viaja em unidades menores inteiras.** Campos de formato `moeda` são serializados como inteiro em centavos (`valorCentavos`), nunca como `number` fracionário, para que soma e comparação no gateway sejam exatas. Use `dinheiro.paraCentavos(valor)` e `dinheiro.deCentavos(inteiro)`; a conversão arredonda meio para cima e rejeita `NaN`. `[codigo]` (`lib-compartilhada` `dinheiro.ts`) e `[runtime]`.

## 2. Ausentes e vazios

**V1. Omitido, `null` e `""` têm significados diferentes no gateway.** Em atualização parcial, um campo omitido (`undefined`) não é alterado; `null` limpa o valor gravado; `""` só é aceito em campos de texto e é rejeitado com 422 em campos numéricos ou de data. `[codigo]` (`validador_esquema.go`; `ClienteDados.salvar` remove chaves `undefined` antes de serializar).

**V2. Listagens omitem chaves nulas.**

- O gateway não inclui no JSON as chaves cujo valor gravado é nulo; no cliente, o campo chega como `undefined`, não como `null`. `[codigo]` (`plataforma-exemplo` `serializador_resposta.go`)
- Para saber se o valor foi gravado como nulo, consulte o registro individual com `ClienteDados.obter(recurso, id, { incluirNulos: true })`, que devolve as chaves nulas explicitamente; a listagem não distingue "nunca preenchido" de "limpo". `[codigo]` (`lib-compartilhada` `cliente-dados.d.ts`)
- Reenviar em atualização parcial um registro vindo de listagem não limpa nada: as chaves ausentes continuam omitidas e o gateway mantém o valor gravado. `[codigo]` e `[runtime]`

## 3. Observações fora do escopo de correção

**O1. Política de reenvio diante de limite de taxa.** O gateway responde 429 com `Retry-After` quando um cliente excede a cota; o SDK reenvia automaticamente até três vezes. Uma correção pontual em tela não deve alterar a política de reenvio nem contornar a cota. O impacto em painéis com muitas consultas paralelas permanece `[a-confirmar]` e está fora do escopo de correções pontuais. `[codigo]` (`transporte.ts`, `limitador.go`).

**O2. Cursores de paginação com validade.** Listagens paginadas devolvem um cursor opaco que expira; um defeito de "página repetida" pode vir de cursor expirado e não da tela. A validade é configurada no gateway por recurso e não deve ser ajustada a partir de uma correção em tela; o valor efetivo por recurso permanece `[a-confirmar]`.

## 4. Limites desta ficha

- Não cobre a estrutura horizontal ou visual da tela (consultar [`../produto-exemplo/anatomia.md`](../produto-exemplo/anatomia.md)).
- Não cobre regras de negócio específicas de cada tela nem comportamento ao vivo dos itens marcados `[a-confirmar]`.
- Em caso de divergência entre a versão instalada do SDK ou do gateway e esta ficha, confira os `.d.ts` instalados e o código real da versão em uso.
- Itens aqui descritos não devem ser alterados sem avaliar os produtos que compartilham a plataforma.
