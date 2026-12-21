from docling.document_converter import DocumentConverter
import sys

def doc_to_markdown(path: str) -> str:
    result = DocumentConverter().convert(path)
    return result.document.export_to_markdown()

if __name__ == "__main__":
    text = doc_to_markdown(sys.argv[1])
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(text)
    print(len(text), "characters written to", sys.argv[2])
