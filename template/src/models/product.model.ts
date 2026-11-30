import { InferSchemaType, Schema, model } from 'mongoose';

// A referência para Category demonstra o relacionamento referencing.
const productSchema = new Schema(
  {
    nome: { type: String, required: true, trim: true, minlength: 2, maxlength: 100 },
    descricao: { type: String, trim: true, maxlength: 500 },
    preco: { type: Number, required: true, min: 0 },
    estoque: { type: Number, required: true, default: 0, min: 0, validate: Number.isInteger },
    ativo: { type: Boolean, default: true },
    categoriaId: { type: Schema.Types.ObjectId, ref: 'Category', required: true },
    tags: [{ type: String, trim: true, maxlength: 40 }],
  },
  { timestamps: true },
);

// Sustenta as consultas recorrentes por categoria e situação do produto.
productSchema.index({ categoriaId: 1, ativo: 1 });
// Sustenta o filtro monitorado no explain (situação + faixa de preço).
productSchema.index({ ativo: 1, preco: 1 });

export type ProductDocument = InferSchemaType<typeof productSchema>;
export const Product = model('Product', productSchema);
