# Pdf2Markdown

A Python utility to convert PDF files to Markdown format with support for tables, images, code blocks, and document structure.

## Overview

The goal of this project is to create a utility executable to convert PDF files to Markdown equivalent files while preserving document structure, tables, images, and code formatting.

## Features

### Document Structure
- **Table of Contents (TOC)**: Extracts PDF table of contents and creates linkable Markdown TOC with proper hierarchy
- **Bookmarks**: Extracts PDF bookmarks and creates linkable anchors
- **Headings**: Detects chapter/section/sub-section structure based on font size and formatting:
  - Level 1 (`#`): Font size > 18pt or bold with size > 14pt
  - Level 2 (`##`): Font size > 14pt or bold with size > 12pt
  - Level 3 (`###`): Font size > 12pt or bold, with length < 80 characters
- **Page Markers**: Inserts HTML comment markers for page boundaries (`<!-- Page N -->`)

### Tables
- Automatically detects and extracts tables from PDF using PyMuPDF's `find_tables()`
- Converts tables to Markdown format with proper column alignment
- Handles cell sanitization (escapes pipe characters, removes newlines)

### Images
- Extracts all images from PDF
- **Embedded as Base64**: Images are embedded as HTML `<img>` tags with base64 data URIs
- Self-contained output - no external image files needed
- Supports JPEG, PNG, and other formats

### Code Block Detection
- **Font-Agnostic Detection**: Scans PDF to identify code fonts dynamically
- **Pattern-Based Detection**: Recognizes code by syntax patterns:
  - Python/shell comments (lines starting with `#`)
  - Variable assignments (`var = value`)
  - Function calls (`function()`)
  - Braces and brackets (`{}`, `[]`)
  - Dollar variables (`$var`, `$operator`)
  - Arrow operators (`->`, `=>`, `::`)
- **Preserved Formatting**: Code blocks maintain original spacing with 4-space indentation
- **Monospace Font Detection**: Identifies Consolas, Courier, Mono, Menlo, and other monospace fonts

### Text Processing
- **Sanitization**: Removes non-ASCII characters (leader dots, control characters)
- **Heading Heuristics**: Prevents false heading detection:
  - Skips lines ending with sentence punctuation (`.`, `,`, `;`, `:`)
  - Skips lines starting with continuation words (and, or, but, while, since, as, the, etc.)
  - Requires uppercase start or non-alpha first character

## Requirements

```
pymupdf>=1.24.0
```

## Usage

```bash
# Basic usage - output file will be <input_filename>.md
python pdf2markdown.py input.pdf

# Specify output file
python pdf2markdown.py input.pdf -o output.md

# With verbose output
python pdf2markdown.py input.pdf -v
```

## Command Line Arguments

| Argument | Description |
|----------|-------------|
| `pdf_path` | Path to the PDF file to convert (required) |
| `-o, --output` | Output Markdown file path (default: same as PDF with .md extension) |
| `-v, --verbose` | Enable verbose output |

## Output

The utility generates a single Markdown file containing:
- Title header
- Table of Contents (if present in PDF)
- Bookmarks (if present in PDF and different from TOC)
- Page-by-page content with preserved structure
- Embedded images (base64)
- Formatted tables
- Code blocks with preserved formatting

## Error Handling

- Validates input file exists and is a PDF
- Handles missing or corrupted images gracefully
- Handles table extraction failures without crashing
- Provides informative error messages for all error conditions
- Returns appropriate exit codes (0 for success, 1 for error)

## Technical Details

### Dependencies
- **PyMuPDF (fitz)**: PDF parsing, text extraction, image extraction, table detection

### File Structure
```
pdf2markdown/
├── pdf2markdown.py      # Main executable script
├── PROJECT_SPEC.md      # This specification file
├── requirements.txt     # Python dependencies
└── CLAUDE.md            # Project instructions for AI assistants
```

### Key Functions

| Function | Description |
|----------|-------------|
| `extract_toc()` | Extracts table of contents from PDF |
| `extract_bookmarks()` | Extracts bookmarks from PDF |
| `extract_images()` | Extracts and saves images from PDF |
| `extract_tables()` | Detects and extracts tables from PDF |
| `format_table_as_markdown()` | Converts table data to Markdown format |
| `analyze_pdf_for_code()` | Scans PDF to identify code characteristics |
| `is_likely_code()` | Determines if text is code based on patterns |
| `sanitize_text()` | Removes non-ASCII characters |
| `generate_markdown()` | Main conversion function |

## Limitations

- Complex layouts may not preserve exact formatting
- Some PDF-specific features (annotations, form fields) are not supported
- Very large PDFs may result in large Markdown files due to embedded images
- Code detection is heuristic-based and may miss some code or misidentify text

## Future Enhancements

- [ ] Option to keep images as separate files (not embedded)
- [ ] Support for PDF annotations
- [ ] Better handling of multi-column layouts
- [ ] Support for mathematical equations
- [ ] Progress indicator for large files
- [ ] Batch processing mode

## Version History

### v1.0.0
- Initial implementation
- TOC and bookmark extraction
- Image extraction and embedding
- Table detection and formatting
- Code block detection
- Heading detection with false-positive prevention
- Base64 image embedding for self-contained output