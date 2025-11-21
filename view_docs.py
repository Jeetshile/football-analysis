import webbrowser
import os

def open_documentation():
    doc_path = os.path.join(os.path.dirname(__file__), 'documentation.html')
    webbrowser.open('file://' + os.path.abspath(doc_path))

if __name__ == "__main__":
    open_documentation()