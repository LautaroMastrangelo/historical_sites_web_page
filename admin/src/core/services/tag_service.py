from src.core import tag
from src.core.board import HistoricalSite

""""Service para tags"""
class TagService:
    @staticmethod
    def get_all_tags():
        return tag.list_tags()

    @staticmethod
    def get_tags_by_site(site_id):
        return tag.get_tags_by_site(site_id)
    
    
    