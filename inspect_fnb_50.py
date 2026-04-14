import pdfplumber
import pathlib

def inspect_fnb_header():
    pdf_path = pathlib.Path("FNB Bank Statements/FNB_PREMIER_CURRENT_ACCOUNT_50.pdf")
    if not pdf_path.exists():
        print(f"File not found: {pdf_path}")
        return

    with pdfplumber.open(pdf_path) as pdf:
        first_page = pdf.pages[0]
        text = first_page.extract_text()
        print("--- Page 1 Text ---")
        print(text)
        print("-------------------")

if __name__ == "__main__":
    inspect_fnb_header()
