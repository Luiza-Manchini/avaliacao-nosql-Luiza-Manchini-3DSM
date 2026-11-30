import { describe, expect, it } from 'vitest';
import { buildProductFilter } from '../src/utils/query-builders';

describe('buildProductFilter', () => {
  it('combina igualdade, intervalo e existência com $and', () => {
    expect(buildProductFilter({
      ativo: 'true',
      precoMin: '100',
      precoMax: '500',
      somenteComDescricao: 'true',
    })).toEqual({
      $and: [
        { ativo: true },
        { preco: { $gte: 100, $lte: 500 } },
        { descricao: { $exists: true } },
      ],
    });
  });

  it('usa $or somente quando modo=ou', () => {
    expect(buildProductFilter({ ativo: 'true', estoqueMax: '5', modo: 'ou' })).toEqual({
      $or: [{ ativo: true }, { estoque: { $lte: 5 } }],
    });
  });

  it('escapa metacaracteres da busca regex', () => {
    expect(buildProductFilter({ termo: 'USB.*' })).toEqual({
      nome: { $regex: 'USB\\.\\*', $options: 'i' },
    });
  });

  it('recusa valores inválidos', () => {
    expect(() => buildProductFilter({ ativo: 'sim' })).toThrow('ativo deve ser true ou false');
    expect(() => buildProductFilter({ precoMin: '500', precoMax: '100' })).toThrow(
      'precoMin não pode ser maior',
    );
  });
});
