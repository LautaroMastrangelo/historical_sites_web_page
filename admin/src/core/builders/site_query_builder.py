from src.core.database import db
from src.core.board.historical_site import HistoricalSite
from src.core.tag.tag import Tag
from .Iquery_builder_site import IQueryBuilderSite
from sqlalchemy.orm import joinedload
PAGE = 1
PER_PAGE = 25

class SiteQueryBuilder(IQueryBuilderSite):
    def __init__(self):
        self.query = (
            db.session.query(HistoricalSite)
            .options(joinedload(HistoricalSite.tags))
        )

    def filter_by_search(self, search):
        self.query = self.query.filter(
            (HistoricalSite.name.ilike(f"%{search}%"))
            | (HistoricalSite.brief_description.ilike(f"%{search}%"))
        )
        return self
    
    def filter_by_name(self, name):
        self.query = self.query.filter(HistoricalSite.name.ilike(f"%{name}%"))
        return self
    
    def filter_by_description(self, description):
        self.query = self.query.filter(HistoricalSite.brief_description.ilike(f"%{description}%"))
        return self

    def filter_by_city(self, city):
        self.query = self.query.filter(HistoricalSite.city.ilike(f"%{city}%"))
        return self

    def filter_by_province(self, province):
        self.query = self.query.filter(HistoricalSite.province == province)
        return self

    def filter_by_tags_ids(self, tags_ids):
        self.query = self.query.join(HistoricalSite.tags).filter(Tag.id.in_(tags_ids))
        return self
    
    def filter_by_tags(self, tags):
        self.query = self.query.join(HistoricalSite.tags).filter(Tag.name.in_(tags))
        return self

    def filter_by_state_of_conservation(self, state_of_conservation):
        self.query = self.query.filter(
            HistoricalSite.state_of_conservation == state_of_conservation
        )
        return self

    def filter_by_lat(self, lat):
        self.query = self.query.filter(HistoricalSite.lat == float(lat))
        return self
    
    def filter_by_lon(self, lon):
        self.query = self.query.filter(HistoricalSite.lon == float(lon))
        return self
    
    def filter_by_radius(self, radius, lat, lon):
        from sqlalchemy import func
        from geoalchemy2.shape import from_shape
        from shapely.geometry import Point

        center_point = from_shape(Point(float(lon), float(lat)), srid=4326)
        self.query = self.query.filter(
            func.ST_DWithin(
                HistoricalSite.geographic_location,
                center_point,
                float(radius)
            )
        )
        return self

    def filter_by_date_range(self, start, end):
        if start:
            self.query = self.query.filter(HistoricalSite.inserted_at >= start)
        if end:
            self.query = self.query.filter(HistoricalSite.inserted_at <= end)
        return self
    
    def filter_by_visibility(self, visibility):
        self.query = self.query.filter(HistoricalSite.visible == bool(int(visibility)))
        return self

    def order_by(self, field, descending=True):
        order_column = getattr(HistoricalSite, field, HistoricalSite.inserted_at)
        if descending:
            order_column = order_column.desc()
        self.query = self.query.order_by(order_column)
        return self

    def get_result(self, page=PAGE, per_page=PER_PAGE):
        total = self.query.count() 
        items = self.query.offset((page - 1) * per_page).limit(per_page).all()
        return [site.to_dict() for site in items], total