"""Bundle the viewer and a GLB into one offline HTML file. Usage: build.py MODEL.glb OUT.html  (needs npm install in viewer/)"""
import base64, subprocess, sys
from pathlib import Path
D = Path(__file__).parent
js = subprocess.run(["npx", "esbuild", "main.js", "--bundle", "--minify", "--format=esm"], cwd=D, capture_output=True, text=True, check=True).stdout.replace("</script", "<\\/script")
h = (D/"template.html").read_text().replace("<!--MODEL-->", '<script type="text/plain" id="model">'+base64.b64encode(Path(sys.argv[1]).read_bytes()).decode()+"</script>").replace("/*BUNDLE*/", js)
Path(sys.argv[2]).write_text(h); print(round(len(h)/1e6, 2), "MB")
