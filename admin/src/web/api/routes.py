def register_api_routes(api):
    from .resources.historical_sites import HistoricalSitesResource, SiteResource
    from .resources.autentication import Auth
    from .resources.api_routes import GetRoutes
    from .resources.reviews import ReviewsResource, SiteReviewsResource
    from .resources.tag import TagResource
    from .resources.favorite import FavoriteResource
    from .resources.historical_site_detail import HistoricalSiteVisitResource
    from .resources.reviews import UserReviewsResource
    
    api.add_resource(GetRoutes, '/api/routes.json')
    api.add_resource(HistoricalSitesResource, '/api/sites') 
    api.add_resource(SiteResource, '/api/sites/<int:site_id>')
    api.add_resource(Auth, '/api/auth')
    api.add_resource(ReviewsResource, '/api/sites/<int:site_id>/reviews/<int:review_id>')
    api.add_resource(SiteReviewsResource, '/api/sites/<int:site_id>/reviews')
    api.add_resource(TagResource, '/api/sites/tags')
    api.add_resource(FavoriteResource, '/api/me/favorites', '/api/sites/<int:site_id>/favorite')
    api.add_resource(HistoricalSiteVisitResource, '/api/sites/<int:site_id>/visit')
    api.add_resource(UserReviewsResource, '/api/users/<int:user_id>/reviews')