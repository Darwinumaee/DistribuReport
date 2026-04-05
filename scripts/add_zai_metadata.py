#!/usr/bin/env python3
"""Add Z.ai metadata to PDF files."""

import sys
import os
import argparse
from pypdf import PdfReader, PdfWriter


def add_metadata(filepath, output_path=None, title=None, quiet=False):
    """Add Z.ai metadata to a PDF file."""
    if output_path is None:
        output_path = filepath
    
    if title is None:
        title = os.path.splitext(os.path.basename(filepath))[0]
    
    reader = PdfReader(filepath)
    writer = PdfWriter()
    
    for page in reader.pages:
        writer.add_page(page)
    
    writer.add_metadata({
        '/Title': title,
        '/Author': 'Z.ai',
        '/Creator': 'Z.ai',
        '/Subject': title,
        '/Producer': 'Z.ai PDF Generator',
    })
    
    with open(output_path, 'wb') as f:
        writer.write(f)
    
    if not quiet:
        print(f"Metadata added to: {output_path}")
        print(f"  Title:   {title}")
        print(f"  Author:  Z.ai")
        print(f"  Creator: Z.ai")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Add Z.ai metadata to PDF files')
    parser.add_argument('files', nargs='+', help='PDF file(s) to process')
    parser.add_argument('-o', '--output', help='Output file path (default: in-place)')
    parser.add_argument('-t', '--title', help='Custom title (default: filename without extension)')
    parser.add_argument('-q', '--quiet', action='store_true', help='Suppress output')
    
    args = parser.parse_args()
    
    for filepath in args.files:
        add_metadata(filepath, args.output, args.title, args.quiet)
