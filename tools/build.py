"""Turn the app page into the phone version: python3 tools/build.py path/to/page.html
Keeps the phone-only parts already in index.html (icons, built-in fonts, offline support)."""
import hashlib, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
new, old = pathlib.Path(sys.argv[1]).read_text(), (root / 'index.html').read_text()

def swap(text, pattern, repl):
    text, n = re.subn(pattern, lambda m: repl, text, count=1, flags=re.S)
    if n != 1:
        sys.exit('Could not find: ' + pattern)
    return text

head = re.search(r'<link rel="manifest".*?</style>\n(?=<style>\n:root)', old, re.S)
tail = re.search(r"<script>if\('serviceWorker'.*?</script>\n", old, re.S)
if not head or not tail:
    sys.exit('Phone parts missing from index.html')
new = swap(new, r'<title>.*?</title>', '<title>Workout</title>')
new = swap(new, r'<meta name="claude:search"[^>]*>\n', '')
new = swap(new, r'<link rel="stylesheet" href="https://fonts\.googleapis[^>]*>\n', head.group(0))
i = new.rindex('</body>')
new = new[:i] + tail.group(0) + new[i:]
(root / 'index.html').write_text(new)
sw = root / 'sw.js'
sw.write_text(swap(sw.read_text(), r"const V='[^']*'", "const V='w-" + hashlib.sha256(new.encode()).hexdigest()[:8] + "'"))
