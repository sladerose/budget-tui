import pdfplumber
import pathlib
import sys

def inspect_fnb_header():
    # Use absolute path
    pdf_path = pathlib.Path(r"C:\Users\slade\shared\Personal\Life\Budget\FNB Bank Statements\FNB_PREMIER_CURRENT_ACCOUNT_41.pdf")
    if not pdf_path.exists():
        print(f"File not found: {pdf_path}")
        return

    with pdfplumber.open(pdf_path) as pdf:
        first_page = pdf.pages[0]
        text = first_page.extract_text()
        print("--- Page 1 Text ---")
        print(text)
        print("-------------------")
        
        # Also extract words to see their coordinates for "Account Number"
        words = first_page.extract_words()
        for w in words:
            if "Account" in w["text"] or "Number" in w["text"]:
                print(f"Word: {w['text']}, x0: {w['x0']}, top: {w['top']}")

if __name__ == "__main__":
    inspect_fnb_header()
