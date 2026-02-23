"""
Modal deployment configuration for Sakura Listener
Deploy with: modal deploy modal_deploy.py
"""

import modal

app = modal.App("sakura-listener")

@app.function(
    image=modal.Image.debian_slim(),
)
@modal.asgi_app()
def web():
    from starlette.applications import Starlette
    from starlette.routing import Mount, Route
    from starlette.staticfiles import StaticFiles
    from starlette.responses import FileResponse
    import os
    
    # Get the directory of this script
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    async def homepage(request):
        return FileResponse(os.path.join(current_dir, "index.html"))
    
    routes = [
        Route("/", homepage),
        Mount("/", app=StaticFiles(directory=current_dir, html=True))
    ]
    
    return Starlette(routes=routes)
