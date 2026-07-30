import re

def clean_markdown(text: str) -> str:
    """
    Cleans markdown formatting from the input text to make it suitable for Text-to-Speech synthesis.
    Strips symbols like hashes, asterisks, links, and replaces them with clean readable text and pauses.
    """
    if not text:
        return ""

    # 1. Remove HTML tags
    text = re.sub(r'<[^>]*>', '', text)

    # 2. Convert Setext-style headers (lines underlined with === or ---) to simple titles with a newline
    text = re.sub(r'^([^\n]+)\n[ \t]*[-=]{3,}[ \t]*$', r'\1\n', text, flags=re.MULTILINE)

    # 3. Process ATX headers, blockquotes, list items, and horizontal rules line-by-line
    lines = []
    for line in text.split('\n'):
        # Strip horizontal rules: lines containing only 3 or more -, *, or _ (with optional spaces)
        if re.match(r'^[ \t]*[-*_]{3,}[ \t]*$', line):
            lines.append("")
            continue

        # Match ATX Header: optional leading space, 1-6 hashes, followed by space, then title
        header_match = re.match(r'^[ \t]*(#{1,6})[ \t]+(.*)$', line)
        if header_match:
            _, content = header_match.groups()
            # Strip trailing hashes (e.g. "# Header #")
            content = re.sub(r'[ \t]*#+[ \t]*$', '', content)
            # Add a period for natural pause if it doesn't end with punctuation
            if content and content[-1] not in ('.', '!', '?', ',', ';', ':'):
                content += '.'
            lines.append(content)
            continue

        # Blockquotes: remove leading > and spaces
        blockquote_match = re.match(r'^[ \t]*>[ \t]*(.*)$', line)
        if blockquote_match:
            lines.append(blockquote_match.group(1))
            continue

        # Unordered list items: starting with -, *, or + followed by space
        # Remove bullet point but keep the list content.
        list_match = re.match(r'^[ \t]*[-*+][ \t]+(.*)$', line)
        if list_match:
            lines.append(list_match.group(1))
            continue

        lines.append(line)

    text = '\n'.join(lines)

    # 4. Remove code blocks: ```language\n code \n``` -> code
    text = re.sub(r'(?<!\\)```[a-zA-Z0-9-]*\n?(.*?)\n?(?<!\\)```', r'\1', text, flags=re.DOTALL)

    # 5. Remove inline code backticks: `code` -> code
    text = re.sub(r'(?<!\\)`(.*?)(?<!\\)`', r'\1', text)

    # 6. Remove image links but keep the alt text: ![alt text](image_url) -> alt text
    text = re.sub(r'(?<!\\)!\[(.*?)(?<!\\)\]\((.*?)(?<!\\)\)', r'\1', text)

    # 7. Remove links but keep the anchor text: [anchor text](url) -> anchor text
    text = re.sub(r'(?<!\\)\[(.*?)(?<!\\)\]\((.*?)(?<!\\)\)', r'\1', text)

    # 8. Remove bold, italic, strikethrough styling
    # **bold** or __bold__ -> bold
    text = re.sub(r'(?<!\\)(\*\*|__)(.*?)(?<!\\)\1', r'\2', text)
    # *italic* or _italic_ -> italic
    text = re.sub(r'(?<!\\)(\*|_)(.*?)(?<!\\)\1', r'\2', text)
    # ~~strikethrough~~ -> strikethrough
    text = re.sub(r'(?<!\\)~~(.*?)(?<!\\)~~', r'\1', text)

    # 9. Clean up escaping backslashes, e.g. \* -> *
    text = re.sub(r'\\([\\`*_{}[\]()#+\-.!])', r'\1', text)

    return text.strip()
