# Template reduzido — Avaliação prática MongoDB DSM

**Aluna:** Luiza Manchini

**Turma:** 3DSM

Solução da avaliação prática em Node.js + TypeScript + Express + Mongoose + MongoDB, organizada em MVC. Os pontos avaliativos foram implementados e validados com uma base MongoDB local de teste.

## Preparação
1. Requer Node.js 20+ e MongoDB local ou Atlas.
2. Copie `.env.example` para `.env` e configure `MONGODB_URI`.
3. Execute `npm install`.
4. Execute `npm run seed` somente em banco de teste (apaga as coleções products e categories).
5. Execute `npm run dev`.
6. Teste `GET http://localhost:3000/api/health`.

## Funcionalidades concluídas

1. `src/models/product.model.ts`: validações e índices compostos.
2. `src/services/product.service.ts`: CRUD com validação de IDs e categoria existente.
3. Filtros permitidos: igualdade, comparação, intervalo, regex, operadores lógicos e `$exists`.
4. Atualização atômica com `$set`/`$inc` e desativação do produto.
5. Paginação com `page`/`limit`, máximo 50 e ordenação estável.
6. Aggregation de estoque por categoria.
7. Evidências reais, roteiro administrativo e coleção Postman em `docs/`.

Consulte `docs/` para modelagem, endpoints, evidências e roteiro de segurança/backup. Nunca versione o arquivo .env nem use o seed em banco com dados reais.
