#!/usr/bin/env python3
"""
PDF to Markdown Converter

Converts PDF files to Markdown format with support for:
- Table of contents
- Bookmarks
- Images/graphs extraction
- Tables
- Chapter/section/sub-section hierarchy
- Robust error handling
"""

import sys
import os
import argparse
import fitz  # PyMuPDF
from pathlib import Path
import base64


def extract_toc(pdf_document):
    """Extract table of contents from PDF."""
    toc = pdf_document.get_toc()
    if not toc:
        return []

    toc_entries = []
    for item in toc:
        level = item[0]
        title = item[1]
        page_number = item[2] if len(item) > 2 else None
        toc_entries.append({
            'level': level,
            'title': title,
            'page': page_number
        })

    return toc_entries


def extract_bookmarks(pdf_document):
    """Extract bookmarks from PDF."""
    bookmarks = pdf_document.get_toc()
    if not bookmarks:
        return []

    bookmark_entries = []
    for item in bookmarks:
        level = item[0]
        title = item[1]
        page_number = item[2] if len(item) > 2 else None
        bookmark_entries.append({
            'level': level,
            'title': title,
            'page': page_number
        })

    return bookmark_entries


def extract_images(pdf_document, output_dir, base_name, embed_images=True):
    """Extract images from PDF. If embed_images, return base64 data for embedding."""
    images = []
    image_count = 0

    # Create output directory even if embedding (for optional external files)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    for page_num in range(len(pdf_document)):
        page = pdf_document[page_num]
        image_list = page.get_images(full=True)

        for img_index, img in enumerate(image_list):
            xref = img[0]
            try:
                base_image = pdf_document.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]

                image_filename = f"{base_name}_img_{image_count}.{image_ext}"
                image_path = os.path.join(output_dir, image_filename)

                # Always save the image file
                with open(image_path, "wb") as f:
                    f.write(image_bytes)

                # Prepare image data
                img_data = {
                    'page': page_num + 1,
                    'filename': image_filename,
                    'alt': f"Image {image_count + 1}",
                    'ext': image_ext
                }

                # If embedding, include base64 data
                if embed_images:
                    b64_data = base64.b64encode(image_bytes).decode('utf-8')
                    mime_type = f"image/{image_ext}" if image_ext in ['png', 'jpeg', 'jpg', 'gif', 'webp'] else f"image/{image_ext}"
                    img_data['base64'] = f"data:{mime_type};base64,{b64_data}"

                images.append(img_data)
                image_count += 1
            except Exception as e:
                print(f"Warning: Could not extract image {xref}: {e}", file=sys.stderr)

    return images


def format_table_as_markdown(table_data):
    """Convert a 2D array to a Markdown table."""
    if not table_data or len(table_data) < 1:
        return None

    # Clean up the data - remove None values and sanitize
    cleaned_data = []
    for row in table_data:
        cleaned_row = []
        for cell in row:
            if cell is None:
                cleaned_row.append("")
            else:
                cell_str = str(cell).strip()
                cell_str = cell_str.replace('\n', ' ')
                cell_str = cell_str.replace('|', '\\|')
                cleaned_row.append(cell_str)
        cleaned_data.append(cleaned_row)

    if not cleaned_data:
        return None

    col_count = max(len(row) for row in cleaned_data)

    # Pad rows to have consistent column count
    for row in cleaned_data:
        while len(row) < col_count:
            row.append("")

    lines = []
    # Header row
    header = cleaned_data[0]
    lines.append("| " + " | ".join(header) + " |")
    # Separator row
    lines.append("| " + " | ".join(["---"] * col_count) + " |")
    # Data rows
    for row in cleaned_data[1:]:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)


def extract_tables(pdf_document):
    """Extract tables from PDF and return as Markdown-formatted strings."""
    tables_by_page = {}

    for page_num in range(len(pdf_document)):
        page = pdf_document[page_num]
        try:
            tables = page.find_tables()
            if tables and hasattr(tables, 'tables') and tables.tables:
                page_tables = []
                for table in tables.tables:
                    try:
                        table_data = table.extract()
                        if table_data and len(table_data) > 0:
                            md_table = format_table_as_markdown(table_data)
                            if md_table:
                                page_tables.append(md_table)
                    except Exception as e:
                        print(f"Warning: Could not extract table on page {page_num + 1}: {e}", file=sys.stderr)
                if page_tables:
                    tables_by_page[page_num + 1] = page_tables
        except Exception as e:
            # find_tables might not be available in older PyMuPDF versions
            pass

    return tables_by_page


def detect_headings(page_text, page_num):
    """Detect headings/sections from page text."""
    headings = []
    blocks = page_text.get_text("dict")["blocks"]

    for block in blocks:
        if block.get("type") == 0:
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = span.get("text", "").strip()
                    size = span.get("size", 0)
                    flags = span.get("flags", 0)
                    is_bold = bool(flags & 16)

                    if size > 18 or (is_bold and size > 14):
                        level = 1
                    elif size > 14 or (is_bold and size > 12):
                        level = 2
                    elif size > 12 or is_bold:
                        level = 3
                    else:
                        continue

                    if text:
                        headings.append({
                            'level': level,
                            'text': text,
                            'page': page_num + 1
                        })

    return headings


def extract_text_content(pdf_document):
    """Extract text content with structure detection."""
    pages_content = []

    for page_num in range(len(pdf_document)):
        page = pdf_document[page_num]
        text_page = page.get_textpage()
        text = page.get_text()
        blocks = page.get_text("dict")["blocks"]

        pages_content.append({
            'page_num': page_num + 1,
            'text': text,
            'blocks': blocks
        })

    return pages_content


def format_heading(text, level):
    """Format a heading with proper Markdown syntax."""
    prefixes = {1: "#", 2: "##", 3: "###", 4: "####", 5: "#####", 6: "######"}
    prefix = prefixes.get(level, "#")
    return f"{prefix} {text}"


def sanitize_anchor(text):
    """Create a valid anchor from text."""
    anchor = text.lower().strip()
    anchor = anchor.replace(" ", "-")
    anchor = "".join(c for c in anchor if c.isalnum() or c in "-_")
    return anchor


def analyze_pdf_for_code(pdf_document):
    """Analyze PDF to detect code characteristics dynamically."""
    code_fonts = set()
    sample_pages = min(20, len(pdf_document))
    monospace_keywords = ['consolas', 'courier', 'mono', 'menlo', 'source code', 'fira code', 'jetbrains']

    for page_num in range(sample_pages):
        page = pdf_document[page_num]
        blocks = page.get_text("dict")["blocks"]

        for block in blocks:
            if block.get("type") == 0:
                for line in block.get("lines", []):
                    line_text = ""
                    fonts_in_line = []

                    for span in line.get("spans", []):
                        text = span.get("text", "").strip()
                        font = span.get("font", "")
                        size = span.get("size", 0)
                        line_text += text
                        fonts_in_line.append((font, size))

                    if line_text.strip() and fonts_in_line:
                        has_braces = any(c in line_text for c in '{}[]')
                        has_assignment = '=' in line_text and not line_text.startswith('=')
                        has_dollar = '$' in line_text
                        has_quotes_colon = ('"' in line_text or "'" in line_text) and ':' in line_text
                        has_comment = line_text.strip().startswith('#')
                        has_paren_call = '(' in line_text and ')' in line_text
                        has_fstring = 'f"' in line_text or "f'" in line_text or ('{' in line_text and '}' in line_text)
                        is_short = len(line_text) < 100

                        is_code_like = (has_braces or has_assignment or has_dollar or
                                       has_quotes_colon or has_comment or has_paren_call or
                                       has_fstring) and is_short

                        if is_code_like:
                            for font, size in fonts_in_line:
                                if font:
                                    code_fonts.add(font.lower())

                        for font, _ in fonts_in_line:
                            font_lower = font.lower()
                            if any(kw in font_lower for kw in monospace_keywords):
                                code_fonts.add(font_lower)

    return {'code_fonts': code_fonts}


def is_likely_code(text, code_analysis=None):
    """Detect if text is likely code based on syntax patterns."""
    if not text or len(text) < 2:
        return False

    if text.strip().startswith('#'):
        return True

    import re
    code_indicators = [
        r'^\s*[\{\}\[\]]',
        r'[\{\}\[\]]\s*$',
        r'^\s*[a-zA-Z_][a-zA-Z0-9_]*\s*=',
        r'^\s*[a-zA-Z_][a-zA-Z0-9_]*\s*\(',
        r'\$\w+',
        r'::',
        r'->',
        r'=>',
    ]

    matches = sum(1 for p in code_indicators if re.search(p, text))
    return matches >= 1


def sanitize_text(text, preserve_spaces=False):
    """Remove non-ASCII and special Unicode characters from text."""
    sanitized = "".join(c for c in text if (ord(c) >= 32 and ord(c) < 127) or c in "\n\t\r")
    if not preserve_spaces:
        sanitized = " ".join(sanitized.split())
    return sanitized


def generate_markdown(pdf_path, output_path=None):
    """Convert PDF to Markdown."""
    pdf_path = os.path.abspath(pdf_path)

    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    if not pdf_path.lower().endswith(".pdf"):
        raise ValueError(f"File must be a PDF: {pdf_path}")

    if output_path:
        output_path = os.path.abspath(output_path)
    else:
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        output_dir = os.path.dirname(pdf_path)
        output_path = os.path.join(output_dir, f"{base_name}.md")

    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    image_dir = os.path.join(output_dir, f"{base_name}_images")

    if not os.path.exists(image_dir):
        os.makedirs(image_dir, exist_ok=True)

    print(f"Processing PDF: {pdf_path}", file=sys.stderr)

    try:
        pdf_document = fitz.open(pdf_path)
    except Exception as e:
        raise RuntimeError(f"Failed to open PDF: {e}")

    code_analysis = analyze_pdf_for_code(pdf_document)
    toc = extract_toc(pdf_document)
    bookmarks = extract_bookmarks(pdf_document)
    images = extract_images(pdf_document, image_dir, base_name)
    tables = extract_tables(pdf_document)
    pages_content = extract_text_content(pdf_document)

    if tables:
        print(f"Found {sum(len(t) for t in tables.values())} tables in PDF", file=sys.stderr)

    markdown_content = []
    markdown_content.append(f"# {base_name}")
    markdown_content.append("")

    if toc:
        markdown_content.append("## Table of Contents")
        markdown_content.append("")
        for entry in toc:
            level = entry['level']
            title = entry['title']
            page = entry['page']
            indent = "  " * (level - 1)
            anchor = sanitize_anchor(title)
            if page:
                markdown_content.append(f"{indent}- [{title}](#{anchor})")
            else:
                markdown_content.append(f"{indent}- {title}")
        markdown_content.append("")

    if bookmarks and bookmarks != toc:
        markdown_content.append("## Bookmarks")
        markdown_content.append("")
        for entry in bookmarks:
            level = entry['level']
            title = entry['title']
            page = entry['page']
            indent = "  " * (level - 1)
            anchor = sanitize_anchor(title)
            if page:
                markdown_content.append(f"{indent}- [{title}](#{anchor})")
            else:
                markdown_content.append(f"{indent}- {title}")
        markdown_content.append("")

    heading_anchors = {}

    for page_data in pages_content:
        page_num = page_data['page_num']
        blocks = page_data['blocks']

        markdown_content.append(f"<!-- Page {page_num} -->")
        markdown_content.append("")

        processed_headings = set()

        for block in blocks:
            if block.get("type") == 0:
                for line in block.get("lines", []):
                    line_text = ""
                    max_size = 0
                    is_bold = False
                    line_fonts = []

                    for span in line.get("spans", []):
                        text = span.get("text", "")
                        size = span.get("size", 0)
                        flags = span.get("flags", 0)
                        font = span.get("font", "")

                        line_text += text
                        line_fonts.append(font.lower())
                        if size > max_size:
                            max_size = size
                        if flags & 16:
                            is_bold = True

                    line_text = line_text.strip()
                    is_code = is_likely_code(line_text, code_analysis)
                    if not is_code and code_analysis['code_fonts']:
                        is_code = any(f in code_analysis['code_fonts'] for f in line_fonts)
                    line_text = sanitize_text(line_text, preserve_spaces=is_code)

                    if not line_text:
                        continue

                    if is_code:
                        markdown_content.append(f"    {line_text}")
                        markdown_content.append("")
                        continue

                    is_likely_heading = not line_text.endswith(('.', ',', ';', ':'))
                    first_char = line_text[0] if line_text else ''
                    starts_like_heading = first_char.isupper() or not first_char.isalpha()

                    level = None
                    if (max_size > 18 or (is_bold and max_size > 14)) and line_text not in processed_headings and is_likely_heading and starts_like_heading:
                        level = 1
                    elif (max_size > 14 or (is_bold and max_size > 12)) and line_text not in processed_headings and is_likely_heading and starts_like_heading and len(line_text) < 100:
                        level = 2
                    elif (max_size > 12 or is_bold) and line_text not in processed_headings and is_likely_heading and starts_like_heading and len(line_text) < 80:
                        continuation_words = ['and', 'or', 'but', 'while', 'since', 'as', 'the', 'a', 'an', 'to', 'for', 'of', 'in', 'on', 'with']
                        first_word = line_text.split()[0].lower() if line_text.split() else ''
                        if first_word not in continuation_words:
                            level = 3

                    if level:
                        processed_headings.add(line_text)
                        anchor = sanitize_anchor(line_text)
                        heading_anchors[anchor] = True
                        markdown_content.append(format_heading(line_text, level))
                        markdown_content.append("")
                    else:
                        markdown_content.append(line_text)
                        markdown_content.append("")

        # Add tables from this page
        if page_num in tables:
            for table_md in tables[page_num]:
                markdown_content.append("")
                markdown_content.append(table_md)
                markdown_content.append("")

        # Add images from this page (embedded as base64)
        page_images = [img for img in images if img['page'] == page_num]
        for img in page_images:
            # Read image file and encode as base64
            img_path = os.path.join(image_dir, img['filename'])
            try:
                with open(img_path, "rb") as img_file:
                    img_data = base64.b64encode(img_file.read()).decode('utf-8')
                # Determine MIME type from extension
                ext = img['filename'].split('.')[-1].lower()
                mime_type = 'image/jpeg' if ext in ['jpg', 'jpeg'] else f'image/{ext}'
                # Embed as HTML img tag with base64 data
                markdown_content.append(f'<img src="data:{mime_type};base64,{img_data}" alt="{img["alt"]}" style="max-width: 100%;" />')
                markdown_content.append("")
            except Exception as e:
                print(f"Warning: Could not embed image {img['filename']}: {e}", file=sys.stderr)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(markdown_content))

    pdf_document.close()
    print(f"Markdown output written to: {output_path}", file=sys.stderr)

    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Convert PDF files to Markdown format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s input.pdf
  %(prog)s input.pdf -o output.md
  %(prog)s "path/to/file.pdf" --output "path/to/output.md"
        """
    )

    parser.add_argument("pdf_path", help="Path to the PDF file to convert")
    parser.add_argument("-o", "--output", dest="output_path", help="Output Markdown file path")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    try:
        output_file = generate_markdown(args.pdf_path, args.output_path)
        print(f"Successfully converted to: {output_file}")
        return 0
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())