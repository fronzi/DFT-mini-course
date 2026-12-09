#!/bin/bash
# Rebuild the PDF versions of the Markdown documents (needs pandoc and xelatex).
#   bash scripts/build_pdfs.sh
cd "$(dirname "$0")/.." || exit 1
# On this Mac the MiKTeX xelatex is broken; prefer TeX Live when it is installed.
[ -d /Library/TeX/texbin ] && PATH=/Library/TeX/texbin:$PATH
for doc in COMMANDS OUTPUT_GUIDE BASIS_SET_NOTES INSTRUCTOR_NOTES THINGS_TO_NOTICE; do
    pandoc "$doc.md" -o "$doc.pdf" --pdf-engine=xelatex \
        -V papersize=a4 -V fontsize=10pt -V geometry=margin=18mm \
        -V mainfont='Arial Unicode MS' -V monofont='Menlo' -V monofontoptions='Scale=0.82' \
        -V colorlinks=true -H scripts/pdf_header.tex \
        && echo "written $doc.pdf"
done
