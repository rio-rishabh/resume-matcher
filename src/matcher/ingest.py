import sys
from pypdf import PdfReader

def read_resume(filename: str) -> list[str]:
    reader = PdfReader(filename)
    resume_content = []
    for page in reader.pages:
        page_content = page.extract_text()
        for line in page_content.splitlines():
            cleaned = line.strip()
            if cleaned:
                resume_content.append(cleaned)
    
    return resume_content

if __name__ == "__main__":
    for number, line in enumerate(read_resume(sys.argv[1]), start=1):
        print(f"{number}: {line}")