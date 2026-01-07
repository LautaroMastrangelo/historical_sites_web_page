from flask import abort, request, render_template, jsonify, g
from src.core.board.feature_flags import FeatureFlags
from src.web.handlers.auth import is_super_admin
from src.core.flag_handlers import FLAG_HANDLERS

def check_flags():
    """
    Middleware para verificar si alguna flag esta activa y bloquear el acceso correspondiente.
    Se ejecuta antes de cada request.
    """
    
    exempt_routes = [
        '/static/',
        '/super_admin/', 
        '/auth/logout', 
        '/auth/authenticate',
        '/api/routes.json',
    ]

    """exit si es una de las rutas exentas"""
    for exempt_route in exempt_routes:
        if request.path.startswith(exempt_route):
            return None
        
    if is_super_admin():
        return None
    
    if request.method == "OPTIONS":
        return None
    
    try:
        flags = FeatureFlags.get_all()
        
        for flag in flags:
            if flag.enabled:
                result = FLAG_HANDLERS[flag.name](flag.message)   
                if result:
                    return result  
        
        return None
        
    except Exception as e:
        print(f"Error checking maintenance mode: {e}")
        if is_super_admin():
            return None
        else:
            abort(500, description="Sistema temporalmente no disponible")