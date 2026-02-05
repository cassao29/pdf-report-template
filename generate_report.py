#!/usr/bin/env python3
"""
PDF Report Generator — Institutional Style
Generates professional PDF reports from Markdown files.

Usage:
    python generate_report.py input.md output.pdf
    python generate_report.py input.md output.pdf --title "Custom Title"
"""

import argparse
import re
import sys
from pathlib import Path

import markdown
from weasyprint import HTML, CSS

# Get the directory where this script is located
SCRIPT_DIR = Path(__file__).parent
STYLES_DIR = SCRIPT_DIR / "styles"
DEFAULT_CSS = STYLES_DIR / "institutional.css"


def load_css(css_path: Path = DEFAULT_CSS) -> str:
    """Load CSS from file or return embedded default."""
    if css_path.exists():
        return css_path.read_text()
    
    # Fallback embedded CSS if file not found
    return """
    @page { margin: 2.5cm 2cm; size: A4; }
    body { font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 10pt; line-height: 1.6; color: #222; }
    h1 { color: #1a3a5c; font-size: 24pt; text-align: center; border-bottom: 3px solid #1a3a5c; padding-bottom: 15px; }
    h2 { color: #1a3a5c; font-size: 14pt; border-bottom: 2px solid #e0e0e0; padding-bottom: 8px; margin-top: 30px; }
    h3 { color: #2c5282; font-size: 11pt; margin-top: 20px; }
    table { border-collapse: collapse; width: 100%; margin: 15px 0; font-size: 9pt; }
    th { background: #1a3a5c; color: white; padding: 10px 12px; text-align: left; }
    td { border: 1px solid #d0d0d0; padding: 8px 12px; }
    tr:nth-child(even) { background: #f7f9fc; }
    code { background: #f4f6f8; padding: 2px 6px; border-radius: 3px; font-size: 8.5pt; }
    """


def colorize_status_indicators(html: str) -> str:
    """Add color styling to status indicators in the HTML."""
    
    # Status patterns and their colors
    replacements = [
        # Success indicators (green)
        (r'✅', '<span style="color: #38a169;">✅</span>'),
        (r'🟢', '<span style="color: #38a169;">🟢</span>'),
        
        # Warning indicators (yellow/orange)
        (r'⚠️', '<span style="color: #d69e2e;">⚠️</span>'),
        (r'🟡', '<span style="color: #d69e2e;">🟡</span>'),
        (r'🟠', '<span style="color: #ed8936;">🟠</span>'),
        
        # Danger indicators (red)
        (r'❌', '<span style="color: #e53e3e;">❌</span>'),
        (r'🔴', '<span style="color: #e53e3e;">🔴</span>'),
        
        # Info indicators (blue)
        (r'🎯', '<span style="color: #3182ce;">🎯</span>'),
        (r'ℹ️', '<span style="color: #3182ce;">ℹ️</span>'),
        
        # Priority indicators
        (r'🔴 Alta', '<span style="color: #e53e3e; font-weight: 600;">🔴 Alta</span>'),
        (r'🟠 Média', '<span style="color: #ed8936; font-weight: 600;">🟠 Média</span>'),
        (r'🟡 Baixa', '<span style="color: #d69e2e; font-weight: 600;">🟡 Baixa</span>'),
        
        # Status text patterns
        (r'\bFuncional\b', '<span style="color: #38a169; font-weight: 500;">Funcional</span>'),
        (r'\bParcial\b', '<span style="color: #d69e2e; font-weight: 500;">Parcial</span>'),
        (r'\bNão implementado\b', '<span style="color: #e53e3e; font-weight: 500;">Não implementado</span>'),
        
        # Risk levels in tables
        (r'>Crítico[s]?<', '><span style="color: #c53030; font-weight: 600;">Crítico</span><'),
        (r'>Alto[s]? Risco<', '><span style="color: #e53e3e; font-weight: 600;">Alto Risco</span><'),
        (r'>Risco Médio<', '><span style="color: #ed8936; font-weight: 600;">Risco Médio</span><'),
        (r'>Risco Baixo<', '><span style="color: #48bb78; font-weight: 600;">Risco Baixo</span><'),
        (r'>Limpo<', '><span style="color: #38a169; font-weight: 600;">Limpo</span><'),
        
        # Score colors
        (r'Verde', '<span style="color: #38a169; font-weight: 500;">Verde</span>'),
        (r'Amarelo', '<span style="color: #d69e2e; font-weight: 500;">Amarelo</span>'),
        (r'Laranja', '<span style="color: #ed8936; font-weight: 500;">Laranja</span>'),
        (r'Vermelho', '<span style="color: #e53e3e; font-weight: 500;">Vermelho</span>'),
    ]
    
    for pattern, replacement in replacements:
        html = re.sub(pattern, replacement, html)
    
    return html


def generate_html(md_content: str, title: str = None, date: str = None) -> str:
    """Convert Markdown to styled HTML."""
    
    # Convert Markdown to HTML
    html_body = markdown.markdown(
        md_content, 
        extensions=['tables', 'fenced_code', 'toc', 'attr_list']
    )
    
    # Apply status colorization
    html_body = colorize_status_indicators(html_body)
    
    # Load CSS
    css_content = load_css()
    
    # Build full HTML document
    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title or 'Relatório'}</title>
    <style>
{css_content}
    </style>
</head>
<body>
{html_body}
</body>
</html>"""
    
    return html


def generate_pdf(input_path: str, output_path: str, title: str = None):
    """Generate PDF from Markdown file."""
    
    input_file = Path(input_path)
    output_file = Path(output_path)
    
    if not input_file.exists():
        print(f"Error: Input file '{input_path}' not found.")
        sys.exit(1)
    
    # Read Markdown content
    md_content = input_file.read_text(encoding='utf-8')
    
    # Extract title from first H1 if not provided
    if not title:
        h1_match = re.search(r'^#\s+(.+)$', md_content, re.MULTILINE)
        if h1_match:
            title = h1_match.group(1)
    
    # Generate HTML
    html_content = generate_html(md_content, title)
    
    # Save HTML for debugging (optional)
    html_path = output_file.with_suffix('.html')
    html_path.write_text(html_content, encoding='utf-8')
    
    # Generate PDF
    HTML(string=html_content).write_pdf(output_file)
    
    print(f"✅ PDF generated: {output_file}")
    print(f"   HTML saved: {html_path}")
    
    return output_file


def main():
    parser = argparse.ArgumentParser(
        description="Generate professional PDF reports from Markdown files."
    )
    parser.add_argument("input", help="Input Markdown file")
    parser.add_argument("output", help="Output PDF file")
    parser.add_argument("--title", help="Document title (optional)")
    
    args = parser.parse_args()
    
    generate_pdf(args.input, args.output, args.title)


if __name__ == "__main__":
    main()
