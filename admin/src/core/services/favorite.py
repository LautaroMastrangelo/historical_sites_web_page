from src.core import auth as user
from src.core.board.historical_site import HistoricalSite
from src.core.database import db


""""Servicio para favoritos"""
class FavoriteService:
    
    @staticmethod
    def get_user_favorites(user_id):
        """Obtiene la lista de sitios favoritos de un usuario"""
        user_obj = user.find_user_by_id(user_id)
        return user_obj.get_favorite_sites_list()

    @staticmethod
    def add_favorite_site(user_id, site_id):
        """Agrega un sitio a favoritos del usuario"""
        user_obj = user.find_user_by_id(user_id)
        site = db.session.query(HistoricalSite).get(site_id)
        user_obj.add_favorite_site(site)
        return {"message": "Sitio agregado a favoritos", "site_id": site_id}

    @staticmethod
    def remove_favorite_site(user_id, site_id):
        """Remueve un sitio de favoritos del usuario"""
        user_obj = user.find_user_by_id(user_id)
        site = db.session.query(HistoricalSite).get(site_id)
        user_obj.remove_favorite_site(site)
        db.session.commit()
        
        return {"message": "Sitio removido de favoritos", "site_id": site_id}
    
    @staticmethod
    def is_favorite(user_id, site_id):
        """Verifica si un sitio está en favoritos"""
        if not user_id or not site_id:
            return False
        
        user_obj = user.find_user_by_id(user_id)
        if not user_obj:
            return False
        
        site = db.session.query(HistoricalSite).get(site_id)
        if not site:
            return False
        
        return user_obj.is_favorite_site(site_id)

