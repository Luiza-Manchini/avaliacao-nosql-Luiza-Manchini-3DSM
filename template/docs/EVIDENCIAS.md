# Evidências da avaliação prática MongoDB

**Nome:** Luiza Manchini

**Turma:** 3DSM

**Data:** 30/11/2026

**Ambiente:** Node.js 24.14.1, MongoDB 8.0.29, banco local exclusivo `avaliacao_nosql_dsm`

**Repositório individual:** `https://github.com/Luiza-Manchini/avaliacao-nosql-Luiza-Manchini-3DSM`

> Nota de compatibilidade: a folha impressa usa o nome conceitual `quantidadeEstoque`; o template oficial fornecido pelo professor, incluindo seed, documentação e exemplos de requisição, usa o campo `estoque`. A implementação mantém `estoque` para permanecer compatível com o projeto-base.

## 1. API e CRUD

Todos os testes abaixo foram executados contra `http://localhost:3000`, com a API conectada ao MongoDB local.

| Operação | Requisição executada | Resultado observado |
|---|---|---|
| Health | `GET /api/health` | HTTP 200, `{"status":"ok","database":true}` |
| Criar | `POST /api/products` | HTTP 201; criou `Monitor Avaliacao Luiza`, com `_id` e timestamps |
| Consultar | `GET /api/products/:id` | HTTP 200; retornou o mesmo produto |
| ID inválido | `GET /api/products/id-invalido` | HTTP 400, sem stack trace |
| Atualizar | `PATCH /api/products/:id` com preço 950 e `estoqueDelta: -2` | HTTP 200; preço 950 e estoque de 10 para 8 |
| Estoque inválido | `PATCH` com `estoqueDelta: -100` | HTTP 400; operação recusada para impedir estoque negativo |
| Excluir/desativar | `DELETE /api/products/:id` | HTTP 200; produto preservado com `ativo: false` |

A atualização traduz campos comuns para `$set` e `estoqueDelta` para `$inc`. Para deltas negativos, o filtro atômico exige estoque suficiente, evitando condição de corrida que produza valor negativo.

## 2. Operadores e filtros

| Conceito | Exemplo executado | Resultado |
|---|---|---|
| Igualdade | `?ativo=true` | Booleano convertido e filtrado por igualdade |
| Comparação | `?estoqueMax=10` | Usa `$lte` |
| Intervalo | `?precoMin=100&precoMax=1000` | Usa `$gte` e `$lte` |
| Regex | `?termo=USB` | 2 produtos; busca sem diferenciar maiúsculas/minúsculas |
| Lógico AND | `?ativo=true&precoMin=100&precoMax=1000` | 7 produtos antes da desativação do produto de teste |
| Lógico OR | `?ativo=true&estoqueMax=0&modo=ou` | Combinação por `$or` |
| Existência | `?somenteComDescricao=true` | Usa `$exists: true` |

O termo de regex é limitado a 80 caracteres e tem metacaracteres escapados. O teste `?preco[$gt]=0` retornou HTTP 400 (`Campos não permitidos`), comprovando que operadores arbitrários do cliente não são enviados ao MongoDB.

## 3. Paginação e aggregation

`GET /api/products?page=1&limit=100` retornou HTTP 200 com `limit: 50`, `total: 17` e `totalPages: 1`. A ordenação é estável por `createdAt` e `_id`. A paginação por cursor seria preferível em coleções muito grandes ou com muitas inserções simultâneas, pois evita o custo crescente e possíveis deslocamentos do `skip`.

Resultado observado em `GET /api/reports/stock-by-category`, antes de desativar o produto criado no teste:

| Categoria | Produtos ativos | Unidades | Valor total em estoque |
|---|---:|---:|---:|
| Armazenamento | 3 | 91 | 18.380,00 |
| Informática | 3 | 16 | 66.500,00 |
| Periféricos | 4 | 72 | 23.958,00 |
| Áudio | 3 | 46 | 6.947,50 |

O pipeline usa `$match`, `$group`, `$multiply`, `$lookup`, `$unwind`, `$project` e `$sort`.

## 4. Modelagem e segurança

- `Product` referencia `Category` por `categoriaId` porque a categoria é compartilhada por vários produtos e pode ser atualizada independentemente. A limitação é exigir consulta adicional ou `$lookup` quando o nome da categoria também é necessário.
- `tags` usa embedding porque são valores pequenos, estáveis e lidos junto com o produto. A limitação é a duplicação se uma mesma informação embutida precisar de alteração global.
- `.env`, `node_modules`, `dist` e `backup` estão no `.gitignore`; a URI não aparece em respostas ou logs.
- Payloads, ObjectIds, números, booleanos e nomes de campos são validados por lista permitida.
- Erros internos retornam mensagem genérica, sem credenciais ou stack trace.
- Em produção, o usuário MongoDB deve ter somente leitura/escrita no banco da aplicação, sem privilégios administrativos.

## 5. Explain

Consulta executada:

```javascript
db.products.find({
  ativo: true,
  preco: { $gte: 100, $lte: 1000 }
}).explain("executionStats")
```

Valores observados:

- `executionTimeMillis`: 1 ms
- `totalDocsExamined`: 6
- `totalKeysExamined`: 6
- `nReturned`: 6
- Plano: `FETCH` com entrada `IXSCAN`
- Índice: `ativo_1_preco_1`

O índice composto restringiu a leitura às chaves correspondentes ao estado e à faixa de preço. Sem ele, uma varredura `COLLSCAN` tenderia a examinar todos os documentos, com custo crescente conforme a coleção aumentasse.

## 6. Backup e restauração

Backup executado somente no banco local de teste:

```bash
mongodump --uri="mongodb://127.0.0.1:27017/avaliacao_nosql_dsm" --out="./backup"
```

Restauração executada em outro banco de teste:

```bash
mongorestore \
  --uri="mongodb://127.0.0.1:27017/avaliacao_nosql_dsm_restore" \
  --nsFrom="avaliacao_nosql_dsm.*" \
  --nsTo="avaliacao_nosql_dsm_restore.*" \
  "./backup/avaliacao_nosql_dsm"
```

Confirmação no banco restaurado: coleções `categories` e `products`, com 4 categorias e 17 produtos. O utilitário informou 21 documentos restaurados e 0 falhas. A pasta `backup/` permanece ignorada pelo Git e não será enviada.

## 7. Verificações automatizadas

- `npm run build`: concluído sem erros.
- `npm test`: teste HTTP do template e testes unitários de filtros/paginação.
- Coleção Postman: `docs/avaliacao-nosql.postman_collection.json`.

## 8. Checklist de conclusão do aluno

- [x] Aplicação iniciada e conectada ao MongoDB.
- [x] Documentos e relacionamento Product–Category compreendidos e implementados.
- [x] Produto cadastrado, consultado, atualizado e excluído/desativado.
- [x] Filtros de igualdade, comparação, intervalo, regex, operadores lógicos e `$exists` executados.
- [x] Atualização com `$set` e `$inc` executada.
- [x] Paginação com limite máximo e ordenação estável implementada.
- [x] Relatório executado com Aggregation Framework.
- [x] Credenciais protegidas, payloads validados e filtros limitados por lista permitida.
- [x] `explain("executionStats")` executado e estatísticas interpretadas.
- [x] Backup e restauração executados em bancos locais de teste.
- [x] Repositório, código, coleção Postman, evidências e relatório PDF preparados para envio.
