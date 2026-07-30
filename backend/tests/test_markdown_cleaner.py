import pytest
from app.services.markdown_cleaner import clean_markdown

def test_clean_headers():
    assert clean_markdown("# Hello World") == "Hello World."
    assert clean_markdown("## Header with Punctuation?") == "Header with Punctuation?"
    assert clean_markdown("### Header #") == "Header."
    assert clean_markdown("Title\n===") == "Title"

def test_clean_emphasis():
    assert clean_markdown("**Bold Text**") == "Bold Text"
    assert clean_markdown("__Bold Text__") == "Bold Text"
    assert clean_markdown("*Italic Text*") == "Italic Text"
    assert clean_markdown("_Italic Text_") == "Italic Text"
    assert clean_markdown("~~Strikethrough~~") == "Strikethrough"
    assert clean_markdown("**Bold** and *Italic* together") == "Bold and Italic together"

def test_clean_links_and_images():
    assert clean_markdown("[Google](https://google.com)") == "Google"
    assert clean_markdown("Check out [our website](http://example.com) for details.") == "Check out our website for details."
    assert clean_markdown("![An Image](image.png)") == "An Image"

def test_clean_lists_and_blockquotes():
    assert clean_markdown("* Bullet 1\n- Bullet 2\n+ Bullet 3") == "Bullet 1\nBullet 2\nBullet 3"
    assert clean_markdown("> This is a blockquote.") == "This is a blockquote."

def test_clean_code():
    assert clean_markdown("Use `print()` to output text.") == "Use print() to output text."
    code_block = """
```python
def hello():
    print("Hello")
```
"""
    assert clean_markdown(code_block) == 'def hello():\n    print("Hello")'

def test_clean_escaping():
    assert clean_markdown(r"\*Not Italic\*") == "*Not Italic*"
    assert clean_markdown(r"\# Not Header") == "# Not Header"

def test_clean_horizontal_rules():
    assert clean_markdown("---\nText after rule") == "Text after rule"
    assert clean_markdown("***\nText after asterisks rule") == "Text after asterisks rule"
