import mongoose, { FilterQuery } from 'mongoose';
import { Category } from '../models/category.model';
import { Product } from '../models/product.model';
import { HttpError } from '../utils/http-error';
import { buildProductFilter as makeProductFilter } from '../utils/query-builders';
import { parsePagination } from '../utils/pagination';

export async function createProduct(data: Record<string, unknown>) {
  ensurePlainObject(data, 'O corpo da requisição');
  rejectUnknownFields(data, CREATE_FIELDS);

  const nome = requireText(data.nome, 'nome', 2, 100);
  const preco = requireNonNegativeNumber(data.preco, 'preco');
  const estoque = requireNonNegativeInteger(data.estoque, 'estoque');
  const categoriaId = await requireExistingCategory(data.categoriaId);

  const payload: Record<string, unknown> = { nome, preco, estoque, categoriaId };
  if (data.descricao !== undefined) payload.descricao = requireText(data.descricao, 'descricao', 1, 500);
  if (data.ativo !== undefined) payload.ativo = requireBoolean(data.ativo, 'ativo');
  if (data.tags !== undefined) payload.tags = requireTags(data.tags);

  return Product.create(payload);
}
export async function getProductById(id: string) {
  requireObjectId(id, 'ID do produto');
  const product = await Product.findById(id);
  if (!product) throw new HttpError(404, 'Produto não encontrado.');
  return product;
}

export function buildProductFilter(query: Record<string, unknown>): FilterQuery<unknown> {
  return makeProductFilter(query);
}

export async function updateProduct(id: string, data: Record<string, unknown>) {
  requireObjectId(id, 'ID do produto');
  ensurePlainObject(data, 'O corpo da requisição');
  rejectUnknownFields(data, UPDATE_FIELDS);

  const set: Record<string, unknown> = {};
  if (data.nome !== undefined) set.nome = requireText(data.nome, 'nome', 2, 100);
  if (data.descricao !== undefined) set.descricao = requireText(data.descricao, 'descricao', 1, 500);
  if (data.preco !== undefined) set.preco = requireNonNegativeNumber(data.preco, 'preco');
  if (data.ativo !== undefined) set.ativo = requireBoolean(data.ativo, 'ativo');
  if (data.tags !== undefined) set.tags = requireTags(data.tags);
  if (data.categoriaId !== undefined) set.categoriaId = await requireExistingCategory(data.categoriaId);

  let estoqueDelta: number | undefined;
  if (data.estoqueDelta !== undefined) estoqueDelta = requireInteger(data.estoqueDelta, 'estoqueDelta');
  if (Object.keys(set).length === 0 && estoqueDelta === undefined) {
    throw new HttpError(400, 'Informe ao menos um campo permitido para atualização.');
  }

  const filter: FilterQuery<unknown> = { _id: id };
  if (estoqueDelta !== undefined && estoqueDelta < 0) {
    filter.estoque = { $gte: Math.abs(estoqueDelta) };
  }
  const update: Record<string, unknown> = {};
  if (Object.keys(set).length > 0) update.$set = set;
  if (estoqueDelta !== undefined) update.$inc = { estoque: estoqueDelta };

  const product = await Product.findOneAndUpdate(filter, update, { new: true, runValidators: true });
  if (product) return product;

  const exists = await Product.exists({ _id: id });
  if (!exists) throw new HttpError(404, 'Produto não encontrado.');
  throw new HttpError(400, 'A atualização deixaria o estoque negativo.');
}
export async function deleteProduct(id: string) {
  requireObjectId(id, 'ID do produto');
  const product = await Product.findByIdAndUpdate(
    id,
    { $set: { ativo: false } },
    { new: true, runValidators: true },
  );
  if (!product) throw new HttpError(404, 'Produto não encontrado.');
  return product;
}

export async function listProducts(query: Record<string, unknown>) {
  rejectUnknownFields(query, QUERY_FIELDS);
  const { page, limit, skip, sort } = parsePagination(query.page, query.limit);
  const filter = makeProductFilter(query);
  const [items, total] = await Promise.all([
    Product.find(filter).sort(sort).skip(skip).limit(limit),
    Product.countDocuments(filter),
  ]);
  return { items, page, limit, total, totalPages: Math.ceil(total / limit) };
}

export async function stockByCategory() {
  return Product.aggregate([
    { $match: { ativo: true } },
    {
      $group: {
        _id: '$categoriaId',
        quantidadeProdutos: { $sum: 1 },
        unidadesEmEstoque: { $sum: '$estoque' },
        valorTotalEstoque: { $sum: { $multiply: ['$preco', '$estoque'] } },
      },
    },
    { $lookup: { from: 'categories', localField: '_id', foreignField: '_id', as: 'categoria' } },
    { $unwind: '$categoria' },
    {
      $project: {
        _id: 0,
        categoriaId: '$_id',
        categoriaNome: '$categoria.nome',
        quantidadeProdutos: 1,
        unidadesEmEstoque: 1,
        valorTotalEstoque: { $round: ['$valorTotalEstoque', 2] },
      },
    },
    { $sort: { categoriaNome: 1 } },
  ]);
}

const CREATE_FIELDS = new Set(['nome', 'descricao', 'preco', 'estoque', 'ativo', 'categoriaId', 'tags']);
const UPDATE_FIELDS = new Set(['nome', 'descricao', 'preco', 'ativo', 'categoriaId', 'tags', 'estoqueDelta']);
const QUERY_FIELDS = new Set([
  'ativo', 'estoqueMax', 'precoMin', 'precoMax', 'termo', 'modo',
  'somenteComDescricao', 'page', 'limit',
]);

function ensurePlainObject(value: unknown, label: string): asserts value is Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) {
    throw new HttpError(400, `${label} deve ser um objeto JSON.`);
  }
}

function rejectUnknownFields(data: Record<string, unknown>, allowed: Set<string>): void {
  const unknown = Object.keys(data).filter((field) => !allowed.has(field));
  if (unknown.length > 0) throw new HttpError(400, `Campos não permitidos: ${unknown.join(', ')}.`);
}

function requireText(value: unknown, field: string, min: number, max: number): string {
  if (typeof value !== 'string') throw new HttpError(400, `${field} deve ser texto.`);
  const normalized = value.trim();
  if (normalized.length < min || normalized.length > max) {
    throw new HttpError(400, `${field} deve conter entre ${min} e ${max} caracteres.`);
  }
  return normalized;
}

function requireNonNegativeNumber(value: unknown, field: string): number {
  if (typeof value !== 'number' || !Number.isFinite(value) || value < 0) {
    throw new HttpError(400, `${field} deve ser um número maior ou igual a zero.`);
  }
  return value;
}

function requireInteger(value: unknown, field: string): number {
  if (typeof value !== 'number' || !Number.isSafeInteger(value)) {
    throw new HttpError(400, `${field} deve ser um número inteiro.`);
  }
  return value;
}

function requireNonNegativeInteger(value: unknown, field: string): number {
  const parsed = requireInteger(value, field);
  if (parsed < 0) throw new HttpError(400, `${field} não pode ser negativo.`);
  return parsed;
}

function requireBoolean(value: unknown, field: string): boolean {
  if (typeof value !== 'boolean') throw new HttpError(400, `${field} deve ser booleano.`);
  return value;
}

function requireObjectId(value: unknown, label: string): asserts value is string {
  if (typeof value !== 'string' || !mongoose.isValidObjectId(value)) {
    throw new HttpError(400, `${label} inválido.`);
  }
}

async function requireExistingCategory(value: unknown): Promise<string> {
  requireObjectId(value, 'categoriaId');
  const exists = await Category.exists({ _id: value });
  if (!exists) throw new HttpError(400, 'categoriaId não corresponde a uma categoria existente.');
  return value;
}

function requireTags(value: unknown): string[] {
  if (!Array.isArray(value) || value.length > 20) {
    throw new HttpError(400, 'tags deve ser um array com no máximo 20 itens.');
  }
  return value.map((tag) => requireText(tag, 'tag', 1, 40));
}
