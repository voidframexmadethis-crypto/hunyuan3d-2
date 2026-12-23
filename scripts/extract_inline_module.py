from pathlib import Path

source = Path('index.html').read_text(encoding='utf-8')
start = source.index('<script type="module">') + len('<script type="module">')
end = source.index('</script>', start)
Path('/tmp/foundry-inline.mjs').write_text(source[start:end], encoding='utf-8')
