import { HttpError } from './http-error';

/** Implementa page/limit, mínimo 1, máximo 50, ordenação estável,
 * skip e metadados. Documentar quando paginação por cursor é preferível.
 */
export function parsePagination(pageValue?: unknown, limitValue?: unknown) {
  const page = parsePositiveInteger(pageValue, 1, 'page');
  const requestedLimit = parsePositiveInteger(limitValue, 10, 'limit');
  const limit = Math.min(requestedLimit, 50);

  return {
    page,
    limit,
    skip: (page - 1) * limit,
    sort: { createdAt: 1 as const, _id: 1 as const },
  };
}

function parsePositiveInteger(value: unknown, fallback: number, field: string): number {
  if (value === undefined) return fallback;
  if (typeof value !== 'string' || !/^\d+$/.test(value)) {
    throw new HttpError(400, `${field} deve ser um número inteiro positivo.`);
  }
  const parsed = Number(value);
  if (!Number.isSafeInteger(parsed) || parsed < 1) {
    throw new HttpError(400, `${field} deve ser um número inteiro positivo.`);
  }
  return parsed;
}
