import pdfplumber
import pathlib
import sys

def inspect_fnb_headers():
    folder = pathlib.Path(r"C:\Users\slade\shared\Personal\Life\Budget\FNB Bank Statements")
    files = list(folder.glob("*.pdf"))
    
    for pdf_path in files[:3]: # Just check first 3
        print(f"\n--- Checking {pdf_path.name} ---")
        with pdfplumber.open(pdf_path) as pdf:
            first_page = pdf.pages[0]
            text = first_page.extract_text()
            # Try to find Account Number
            import re
            m = re.search(r"(?:Account|Account Number)\s*:\s*(\d+)", text, re.IGNORECASE)
            if m:
                print(f"Found Account Number: {m.group(1)}")
            else:
                # Try the "Account : [Number]" format near the institution name
                m = re.search(r"FNB.*?Account\s*:\s*(\d+)", text, re.IGNORECASE | re.DOTALL)
                if m:
                     print(f"Found via FNB pattern: {m.group(1)}")
                else:
                    print("Account Number NOT found via simple regex")
                    # Print first few lines of text
                    print("Start of text:", text[:300])

if __name__ == "__main__":
    inspect_fnb_headers()
