from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "Relatorio_P2_MongoDB_Luiza_Manchini_3DSM.pdf"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

pdfmetrics.registerFont(TTFont("DejaVu", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))

NAVY = colors.HexColor("#16324F")
BLUE = colors.HexColor("#2563A6")
LIGHT_BLUE = colors.HexColor("#EAF2F8")
LIGHT_GRAY = colors.HexColor("#F4F6F8")
GREEN = colors.HexColor("#177245")
TEXT = colors.HexColor("#263238")
MUTED = colors.HexColor("#607D8B")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="BodyDV", fontName="DejaVu", fontSize=9.2, leading=13.2, textColor=TEXT, spaceAfter=5))
styles.add(ParagraphStyle(name="SmallDV", fontName="DejaVu", fontSize=7.7, leading=10.4, textColor=TEXT))
styles.add(ParagraphStyle(name="SmallWhiteDV", fontName="DejaVu-Bold", fontSize=7.7, leading=10.4, textColor=colors.white))
styles.add(ParagraphStyle(name="TitleDV", fontName="DejaVu-Bold", fontSize=23, leading=28, textColor=NAVY, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="SubTitleDV", fontName="DejaVu", fontSize=12, leading=17, textColor=MUTED, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="H1DV", fontName="DejaVu-Bold", fontSize=15, leading=19, textColor=NAVY, spaceBefore=2, spaceAfter=9))
styles.add(ParagraphStyle(name="H2DV", fontName="DejaVu-Bold", fontSize=10.5, leading=14, textColor=BLUE, spaceBefore=7, spaceAfter=4))
styles.add(ParagraphStyle(name="CodeDV", fontName="Courier", fontSize=7.6, leading=10.2, textColor=colors.HexColor("#1F2937"), backColor=LIGHT_GRAY, borderPadding=7, spaceBefore=4, spaceAfter=7))
styles.add(ParagraphStyle(name="BadgeDV", fontName="DejaVu-Bold", fontSize=8, leading=10, textColor=colors.white, alignment=TA_CENTER))


def header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 16 * mm, width, 16 * mm, fill=1, stroke=0)
    canvas.setFont("DejaVu-Bold", 8.5)
    canvas.setFillColor(colors.white)
    canvas.drawString(18 * mm, height - 10.5 * mm, "FATEC Jacarei | Banco de Dados Nao Relacional")
    canvas.setFont("DejaVu", 7.8)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 11 * mm, "Luiza Manchini | 3DSM | Avaliacao pratica MongoDB")
    canvas.drawRightString(width - 18 * mm, 11 * mm, f"Pagina {doc.page}")
    canvas.restoreState()


doc = BaseDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=24 * mm,
    bottomMargin=18 * mm,
    title="Relatorio P2 MongoDB - Luiza Manchini - 3DSM",
    author="Luiza Manchini",
)
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=header_footer)])


def p(text, style="BodyDV"):
    text = text.replace("\n+", "\n")
    return Paragraph(text, styles[style])


def table(data, widths, header=True):
    wrapped = []
    for row_index, row in enumerate(data):
        style = "SmallWhiteDV" if header and row_index == 0 else "SmallDV"
        wrapped.append([cell if not isinstance(cell, str) else p(cell, style) for cell in row])
    t = Table(wrapped, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("FONTNAME", (0, 0), (-1, -1), "DejaVu"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.8),
        ("LEADING", (0, 0), (-1, -1), 10.5),
        ("TEXTCOLOR", (0, 0), (-1, -1), TEXT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CFD8DC")),
        ("ROWBACKGROUNDS", (0, 1 if header else 0), (-1, -1), [colors.white, LIGHT_GRAY]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands.extend([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "DejaVu-Bold"),
        ])
    t.setStyle(TableStyle(commands))
    return t


story = []
story.extend([
    Spacer(1, 30 * mm),
    p("RELATORIO P2", "TitleDV"),
    p("Avaliacao pratica de MongoDB, Mongoose e API REST", "SubTitleDV"),
    Spacer(1, 13 * mm),
    Table(
        [
            [p("ALUNA", "SmallWhiteDV"), p("Luiza Manchini", "H2DV")],
            [p("TURMA", "SmallWhiteDV"), p("3DSM", "H2DV")],
            [p("DATA", "SmallWhiteDV"), p("30/11/2026", "H2DV")],
            [p("DISCIPLINA", "SmallWhiteDV"), p("Banco de Dados Nao Relacional", "H2DV")],
        ],
        colWidths=[37 * mm, 102 * mm],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), NAVY),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.white),
            ("BACKGROUND", (1, 0), (1, -1), LIGHT_BLUE),
            ("BOX", (0, 0), (-1, -1), 0.7, NAVY),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.white),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]),
    ),
    Spacer(1, 15 * mm),
    p("Repositorio individual", "H2DV"),
    p('<link href="https://github.com/Luiza-Manchini/avaliacao-nosql-Luiza-Manchini-3DSM" color="#2563A6">github.com/Luiza-Manchini/avaliacao-nosql-Luiza-Manchini-3DSM</link>'),
    Spacer(1, 8 * mm),
    p("Resultado geral", "H2DV"),
    p("API REST concluida com modelagem documental, CRUD, filtros seguros, paginacao, aggregation, explain, backup e restauracao. Compilacao aprovada e 8 testes automatizados aprovados."),
])

story.append(PageBreak())
story.extend([
    p("1. Escopo e modelagem", "H1DV"),
    p("A solucao administra produtos e categorias em uma API REST com Node.js, TypeScript, Express, Mongoose e MongoDB. Cada produto possui nome, descricao, preco, estoque, situacao, tags, timestamps e referencia obrigatoria para uma categoria."),
    p("Referencing e embedding", "H2DV"),
    table([
        ["Estrategia", "Uso no projeto", "Justificativa e limitacao"],
        ["Referencing", "Product.categoriaId -> Category", "Categoria e compartilhada e atualizada separadamente. Exige populate ou lookup para obter seus dados."],
        ["Embedding", "tags dentro de Product", "Valores pequenos e lidos com o produto. Pode duplicar informacao caso passe a exigir alteracao global."],
    ], [29 * mm, 51 * mm, 91 * mm]),
    p("Validacoes e indices", "H2DV"),
    p("Nome normalizado com trim e limites de tamanho; preco nao negativo; estoque obrigatorio, inteiro e nao negativo; categoriaId valida e existente; tags limitadas. Foram definidos os indices compostos <b>{ categoriaId: 1, ativo: 1 }</b> e <b>{ ativo: 1, preco: 1 }</b>."),
    p("Seguranca aplicada", "H2DV"),
    table([
        ["Medida", "Aplicacao"],
        ["Credenciais", ".env ignorado pelo Git; URI nao e exibida em logs ou respostas."],
        ["Payload", "Somente campos permitidos, tipos esperados e ObjectIds validos."],
        ["Consultas", "Filtros montados no servidor; operadores arbitrarios sao recusados."],
        ["Regex", "Termo com no maximo 80 caracteres e metacaracteres escapados."],
        ["Erros", "Sem stack trace, URI, senha ou detalhes internos na resposta."],
    ], [38 * mm, 133 * mm]),
])

story.append(PageBreak())
story.extend([
    p("2. Endpoints e resultados", "H1DV"),
    table([
        ["Metodo", "Endpoint", "Resultado testado"],
        ["GET", "/api/health", "HTTP 200; status ok e database true"],
        ["POST", "/api/products", "HTTP 201; documento com _id e timestamps"],
        ["GET", "/api/products/:id", "HTTP 200; ID invalido retorna 400"],
        ["GET", "/api/products", "Filtros, ordenacao e paginacao"],
        ["PATCH", "/api/products/:id", "$set e $inc; impede estoque negativo"],
        ["DELETE", "/api/products/:id", "Desativacao logica com ativo=false"],
        ["GET", "/api/reports/stock-by-category", "Relatorio agregado por categoria"],
    ], [18 * mm, 63 * mm, 90 * mm]),
    p("Filtros obrigatorios", "H2DV"),
    table([
        ["Conceito", "Exemplo", "Operador"],
        ["Igualdade", "ativo=true", "igualdade booleana"],
        ["Comparacao", "estoqueMax=10", "$lte"],
        ["Intervalo", "precoMin=100&precoMax=1000", "$gte e $lte"],
        ["Regex", "termo=USB", "$regex com option i"],
        ["Logicos", "ativo=true&estoqueMax=0&modo=ou", "$or; padrao e $and"],
        ["Existencia", "somenteComDescricao=true", "$exists"],
    ], [30 * mm, 92 * mm, 49 * mm]),
    p("Paginacao", "H2DV"),
    p("O teste <b>page=1&amp;limit=100</b> retornou limit 50, confirmando o limite maximo. A ordenacao usa createdAt e _id para estabilidade. A paginacao por cursor seria preferivel em colecoes muito grandes ou com insercoes concorrentes."),
    p("Atualizacao atomica", "H2DV"),
    p("O PATCH alterou preco de 899,90 para 950,00 e estoque de 10 para 8. Uma tentativa posterior de estoqueDelta -100 retornou HTTP 400, preservando o estoque valido."),
])

story.append(PageBreak())
story.extend([
    p("3. Aggregation Framework", "H1DV"),
    p("O pipeline seleciona produtos ativos, agrupa por categoria, soma produtos e unidades, calcula preco x estoque, relaciona Category, projeta os campos finais e ordena pelo nome."),
    p("$match -> $group/$multiply -> $lookup -> $unwind -> $project -> $sort", "CodeDV"),
    table([
        ["Categoria", "Produtos ativos", "Unidades", "Valor total"],
        ["Armazenamento", "3", "91", "R$ 18.380,00"],
        ["Informatica", "3", "16", "R$ 66.500,00"],
        ["Perifericos", "4", "72", "R$ 23.958,00"],
        ["Audio", "3", "46", "R$ 6.947,50"],
    ], [55 * mm, 38 * mm, 32 * mm, 46 * mm]),
    Spacer(1, 5 * mm),
    p("4. Monitoramento com explain", "H1DV"),
    p('db.products.find({ ativo: true, preco: { $gte: 100, $lte: 1000 } })\n  .explain("executionStats")', "CodeDV"),
    table([
        ["Metrica", "Valor observado"],
        ["executionTimeMillis", "1 ms"],
        ["totalDocsExamined", "6"],
        ["totalKeysExamined", "6"],
        ["nReturned", "6"],
        ["Plano", "FETCH com entrada IXSCAN"],
        ["Indice", "ativo_1_preco_1"],
    ], [70 * mm, 101 * mm]),
    p("O indice restringiu a leitura as chaves correspondentes ao estado e a faixa de preco. Sem esse indice, uma varredura de colecao tenderia a examinar todos os documentos."),
])

story.append(PageBreak())
story.extend([
    p("5. Backup e restauracao", "H1DV"),
    p('mongodump --uri="mongodb://127.0.0.1:27017/avaliacao_nosql_dsm" --out="./backup"', "CodeDV"),
    p('mongorestore --uri="mongodb://127.0.0.1:27017/avaliacao_nosql_dsm_restore" \\\n+  --nsFrom="avaliacao_nosql_dsm.*" --nsTo="avaliacao_nosql_dsm_restore.*" \\\n+  "./backup/avaliacao_nosql_dsm"', "CodeDV"),
    p("A restauracao foi executada apenas em banco local de teste. Confirmacao: colecoes categories e products, 4 categorias, 17 produtos, 21 documentos restaurados e 0 falhas. A pasta backup permanece ignorada pelo Git."),
    p("6. Verificacao final", "H1DV"),
    table([
        ["Item", "Status"],
        ["Conexao com MongoDB e health check", "APROVADO"],
        ["CRUD e validacoes", "APROVADO"],
        ["Filtros e operadores", "APROVADO"],
        ["Paginacao com limite 50", "APROVADO"],
        ["Aggregation por categoria", "APROVADO"],
        ["Explain com IXSCAN", "APROVADO"],
        ["Backup e restauracao", "APROVADO"],
        ["npm run build", "APROVADO"],
        ["npm test - 8 testes", "APROVADO"],
        ["Colecao Postman", "INCLUIDA"],
    ], [119 * mm, 52 * mm]),
    Spacer(1, 8 * mm),
    KeepTogether([
        p("Arquivos entregues", "H2DV"),
        p("Codigo-fonte TypeScript executavel; docs/EVIDENCIAS.md; colecao Postman; testes automatizados; package-lock.json; este relatorio em PDF. O arquivo .env, node_modules, dist e dumps nao foram versionados."),
    ]),
])

doc.build(story)
print(OUTPUT)
