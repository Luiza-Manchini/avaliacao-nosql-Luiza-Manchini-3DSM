import { describe, expect, it } from 'vitest';
import { parsePagination } from '../src/utils/pagination';

describe('parsePagination', () => {
  it('aplica os valores padrão e ordenação estável', () => {
    expect(parsePagination()).toEqual({
      page: 1,
      limit: 10,
      skip: 0,
      sort: { createdAt: 1, _id: 1 },
    });
  });

  it('limita o máximo a 50 e calcula skip', () => {
    expect(parsePagination('3', '100')).toMatchObject({ page: 3, limit: 50, skip: 100 });
  });

  it('recusa página inválida', () => {
    expect(() => parsePagination('0', '10')).toThrow('page deve ser um número inteiro positivo');
  });
});
