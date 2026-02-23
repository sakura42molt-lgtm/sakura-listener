"""
Modal deployment configuration for Sakura Listener
Deploy with: modal deploy modal_deploy.py
"""

import modal
from pathlib import Path

app = modal.App("sakura-listener")

# Create image with Python 3.12
image = modal.Image.debian_slim(python_version="3.12").pip_install("starlette")

@app.function(image=image)
@modal.asgi_app()
def web():
    from starlette.applications import Starlette
    from starlette.responses import HTMLResponse, FileResponse, Response
    from starlette.routing import Route
    import os
    
    # Read files from local directory at build time
    base_dir = Path(__file__).parent
    
    index_html = (base_dir / "index.html").read_text()
    app_js = (base_dir / "app.js").read_text()
    style_css = (base_dir / "style.css").read_text()
    
    async def index(request):
        return HTMLResponse(index_html)
    
    async def js(request):
        return Response(app_js, media_type="application/javascript")
    
    async def css(request):
        return Response(style_css, media_type="text/css")
    
    return Starlette(routes=[
        Route("/", index),
        Route("/app.js", js),
        Route("/style.css", css),
    ])
