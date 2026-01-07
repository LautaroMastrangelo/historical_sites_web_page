from src.core.builders.review_query_builder import ReviewQueryBuilder
from src.core import board

class ReviewGetService:
    @staticmethod
    def simplify_review_data(review):
        return {
            "id": review["id"],
            "created_at": review["created_at"],
            "rating": review["rating"],
            "content": review["content"],
            "site_id": review["site"]["id"],
            "site_name": review["site"]["name"],
            "user_id": review["user"]["id"],
            "user_email": review["user"]["email"]
        }

    @staticmethod
    def get_approved_reviews_for_site(site_id):
        review_search_service = ReviewSearchService()
        reviews_data, total = review_search_service.search(site_id=site_id, state=board.ReviewStatus.APROBADA)
        
        simplified_reviews = []
        for review in reviews_data:
            simplified_reviews.append(ReviewGetService.simplify_review_data(review))
        
        return simplified_reviews, total
    
    @staticmethod
    def get_review_by_id(review_id):
        review_search_service = ReviewSearchService()
        review = (review_search_service.search_by_id(review_id)).to_dict()
        return ReviewGetService.simplify_review_data(review)
    
    @staticmethod
    def get_user_reviews_on_site(user_id, site_id):
        review_search_service = ReviewSearchService()
        review = review_search_service.get_review_by_user_and_site(user_id, site_id)
        if review:
            return ReviewGetService.simplify_review_data(review)
        return None
    
    @staticmethod
    def get_user_reviews(user_id):
        return board.get_reviews_by_user_id(user_id)

"""
Mapea las funciones del query builder con los posibles filtros
valores por defecto de paginacion
"""
FILTER_MAP = {
    'state': 'filter_by_state',
    'site_id': 'filter_by_site_id',
    'rating': 'filter_by_rating',
    'user_email': 'filter_by_user_email',
}
PAGE = 1
PER_PAGE = 25

class ReviewSearchService:
    def __init__(self):
       self.query_builder = ReviewQueryBuilder()

    def _basic_search(self, **filtros):
        for key, method_name in FILTER_MAP.items():
            if key in filtros and filtros[key]:
                method = getattr(self.query_builder, method_name)
                method(filtros[key])

        if filtros.get('date_from') and filtros.get('date_to'):
            self.query_builder.filter_by_date(
                filtros.get('date_from'),
                filtros.get('date_to')
            )

        if filtros.get('order_by'):
            self.query_builder.order_by(
                filtros.get('order_by'),
                descending=filtros.get('order_dir', 'desc') == 'desc'
            )
    
    def search(self, **filtros):
        self._basic_search(**filtros)
        return self.query_builder.get_results(
            page=filtros.get('page', PAGE),
            per_page=filtros.get('per_page', PER_PAGE)
        )
    
    def search_by_id(self, review_id):
        return board.get_review_by_id(review_id)
    
    def get_review_by_user_and_site(self, user_id, site_id):
        self.query_builder.filter_by_user_id(user_id)
        self.query_builder.filter_by_site_id(site_id)
        reviews, total = self.query_builder.get_results(
            page=1,
            per_page=1
        )
        if total > 0:
            return reviews[0]
        return None