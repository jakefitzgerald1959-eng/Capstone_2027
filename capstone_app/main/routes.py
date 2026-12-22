from . import main_bp


@main_bp.get("/health")
def health():
    return {"status": "ok"}, 200
