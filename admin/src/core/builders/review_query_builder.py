from src.core.database import db
from src.core.board.review import Review
from src.core import auth

PAGE = 1
PER_PAGE = 25

class ReviewQueryBuilder:
    def __init__(self):
        self.query = db.session.query(Review)

    def filter_by_state(self, state):
        self.query = self.query.filter(Review.status == state)
        return self   
    
    def filter_by_user_id(self, user_id):
        self.query = self.query.filter(Review.user_id == user_id)
        return self

    def filter_by_site_id(self, site_id):
        self.query = self.query.filter(Review.site_id == site_id)
        return self

    def filter_by_rating(self, rating):
        rating_int = int(rating)
        self.query = self.query.filter(
            Review.rating >= rating_int,
            Review.rating < rating_int + 1
        )
        return self

    def filter_by_date(self, start_date, end_date):
        if start_date:
            self.query = self.query.filter(Review.created_at >= start_date)
        if end_date:
            self.query = self.query.filter(Review.created_at <= end_date)
        return self
    
    def filter_by_user_email(self, email):
        user = auth.find_user(email)
        
        if user is None:
            self.query = self.query.filter(False)
        else:
            self.query = self.query.filter(Review.user == user)
        
        return self

    def order_by(self, field, descending=True):
        order_column = getattr(Review, field, Review.created_at)
        
        if descending:
            self.query = self.query.order_by(order_column.desc())
        else:
            self.query = self.query.order_by(order_column.asc())
        
        return self
    
    def _get_paginated_items(self, page=PAGE, per_page=PER_PAGE):
        offset = (page - 1) * per_page
        return self.query.offset(offset).limit(per_page).all()
    
    def get_results(self, page=PAGE, per_page=PER_PAGE):
        total = self.query.count()
        items = self._get_paginated_items(page, per_page)
        return [review.to_dict() for review in items], total