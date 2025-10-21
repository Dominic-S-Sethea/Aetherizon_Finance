# TARGET_FILE: E:\Aetherizon\inject_from_clipboard.py
import pyperclip
import os

def inject_code():
    """
    Reads code from the clipboard, identifies the target file using '# TARGET_FILE:',
    and writes the code to that file, creating directories if necessary.
    """
    clipboard_content = pyperclip.paste()

    if not clipboard_content:
        print("❌ Error: Clipboard is empty. Please copy the code block first.")
        return

    # Find the target file path
    lines = clipboard_content.splitlines()
    target_file_path = None
    code_start_index = 0

    for i, line in enumerate(lines):
        if line.startswith("# TARGET_FILE:"):
            # Extract the path, handling potential spaces
            target_file_path = line.split("# TARGET_FILE:", 1)[1].strip()
            code_start_index = i + 1 # Code starts after the directive line
            break

    if not target_file_path:
        print("❌ Error: '# TARGET_FILE:' directive not found in clipboard content.")
        return

    # Extract the code content (everything after the directive)
    code_content = "\n".join(lines[code_start_index:])

    # Ensure the target directory exists
    os.makedirs(os.path.dirname(target_file_path), exist_ok=True)

    try:
        with open(target_file_path, 'w', encoding='utf-8') as f:
            f.write(code_content)
        print(f"✅ Code successfully injected into: {target_file_path}")
    except Exception as e:
        print(f"❌ Error writing file: {e}")

if __name__ == "__main__":
    inject_code()