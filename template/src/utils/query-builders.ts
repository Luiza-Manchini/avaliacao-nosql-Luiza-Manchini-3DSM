import { FilterQuery } from 'mongoose';
import { HttpError } from './http-error';

/** Constrói filtros explicitamente a partir de query strings permitidas.
 * Demonstrar igualdade, comparação, intervalo, regex escapada, $and/$or e $exists.
 * NUNCA use Model.find(req.query) ou Model.find(req.body), nem aceite operadores arbitrários.
 */
export function buildProductFilter(query: Record<string, unknown>): FilterQuery<Record<string, unknown>> {
  const conditions: FilterQuery<Record<string, unknown>>[] = [];

  if (query.ativo !== undefined) {
    conditions.push({ ativo: parseBoolean(query.ativo, 'ativo') });
  }

  if (query.estoqueMax !== undefined) {
    conditions.push({ estoque: { $lte: parseNonNegativeNumber(query.estoqueMax, 'estoqueMax') } });
  }

  const price: { $gte?: number; $lte?: number } = {};
  if (query.precoMin !== undefined) price.$gte = parseNonNegativeNumber(query.precoMin, 'precoMin');
  if (query.precoMax !== undefined) price.$lte = parseNonNegativeNumber(query.precoMax, 'precoMax');
  if (price.$gte !== undefined && price.$lte !== undefined && price.$gte > price.$lte) {
    throw new HttpError(400, 'precoMin não pode ser maior que precoMax.');
  }
  if (Object.keys(price).length > 0) conditions.push({ preco: price });

  if (query.termo !== undefined) {
    const termo = parseSingleString(query.termo, 'termo').trim();
    if (termo.length < 1 || termo.length > 80) {
      throw new HttpError(400, 'termo deve conter entre 1 e 80 caracteres.');
    }
    const safeTerm = termo.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    conditions.push({ nome: { $regex: safeTerm, $options: 'i' } });
  }

  if (query.somenteComDescricao !== undefined) {
    const exists = parseBoolean(query.somenteComDescricao, 'somenteComDescricao');
    conditions.push({ descricao: { $exists: exists } });
  }

  if (query.modo !== undefined && query.modo !== 'ou') {
    throw new HttpError(400, 'modo deve ser "ou" quando informado.');
  }

  if (conditions.length === 0) return {};
  if (conditions.length === 1) return conditions[0];
  return query.modo === 'ou' ? { $or: conditions } : { $and: conditions };
}

function parseSingleString(value: unknown, field: string): string {
  if (typeof value !== 'string') throw new HttpError(400, `${field} deve ser informado uma única vez.`);
  return value;
}

function parseBoolean(value: unknown, field: string): boolean {
  const parsed = parseSingleString(value, field);
  if (parsed !== 'true' && parsed !== 'false') {
    throw new HttpError(400, `${field} deve ser true ou false.`);
  }
  return parsed === 'true';
}

function parseNonNegativeNumber(value: unknown, field: string): number {
  const parsed = Number(parseSingleString(value, field));
  if (!Number.isFinite(parsed) || parsed < 0) {
    throw new HttpError(400, `${field} deve ser um número maior ou igual a zero.`);
  }
  return parsed;
}
