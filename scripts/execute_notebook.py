from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient

path = Path(sys.argv[1] if len(sys.argv)>1 else 'notebooks/01_data_quality.ipynb')
book = nbformat.read(path, as_version=4)
NotebookClient(book, timeout=240, kernel_name='python3').execute()
nbformat.write(book, path)
