# 📄 PDF Report Template — Estilo Institucional

Template para geração de relatórios PDF profissionais no estilo CEAGESP/institucional.

## Uso Rápido

```bash
python generate_report.py input.md output.pdf
```

## Características

- **Estilo sóbrio e profissional** — Cores em azul marinho (#1a3a5c)
- **Header/Footer** — Título no topo, paginação no rodapé
- **Tabelas formatadas** — Alternância de cores, bordas limpas
- **Indicadores visuais** — Cores para status (✅🟢, ⚠️🟡, ❌🔴)
- **Tipografia** — Helvetica Neue, texto justificado
- **Responsivo** — Quebra de página inteligente

## Estrutura

```
report-template/
├── README.md           # Esta documentação
├── generate_report.py  # Script de geração
├── styles/
│   └── institutional.css   # CSS do template
└── examples/
    └── sample_report.md    # Exemplo de relatório
```

## Dependências

```bash
pip install markdown weasyprint
```

## Personalização

Edite `styles/institutional.css` para ajustar:
- Cores principais (`--primary-color`)
- Margens da página
- Tamanhos de fonte
- Estilos de tabela

## Licença

MIT — Use livremente em seus projetos.
