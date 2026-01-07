from src.core.builders.site_query_builder import SiteQueryBuilder
from src.core import tag, board
from src.core.services.verification_service import RequestValidationService

"""Service para obetener datos de los sitios historicos"""
class SiteGetDataService:
    @staticmethod
    def get_sites_data(request_args):
        """
        Extrae la lógica de búsqueda de sitios históricos para reutilizar en web y API.
        Recibe los argumentos de la petición y devuelve un diccionario con los datos de sitios y de la paginación.
        """

        page, per_page = RequestValidationService.validate_pagination_params(
            request_args.get('page'),
            request_args.get('per_page', 25),
            max_per_page=25
        )

        filter_parameters = {
            'search': request_args.get('search', ''),
            'name': request_args.get('name', ''),
            'description': request_args.get('description', ''),
            'city': request_args.get('city', ''),
            'province': request_args.get('province', ''),
            'state_of_conservation': request_args.get('state_of_conservation', ''),
            'tags_ids': request_args.getlist('tags'),
            'tags': request_args.getlist('tags'),
            'date_from': request_args.get('date_from', ''),
            'date_to': request_args.get('date_to', ''),
            'lat': request_args.get('lat', ''),
            'lon': request_args.get('lon', ''),
            'radius': request_args.get('radius', ''),
            'order_by': request_args.get('order_by', 'inserted_at'),
            'order_dir': request_args.get('order_dir', 'desc')
        }

        visible_values = request_args.getlist('visible')
        visible = '1' if '1' in visible_values else ('0' if '0' in visible_values else None)
        
        service = SiteSearchService()
        items, total = service.search(
            **filter_parameters,
            visible=visible,
            page=page,
            per_page=per_page
        )
        total_pages = (total + per_page - 1) // per_page if per_page else 1

        provincias = board.list_all_provinces()
        tags = tag.list_tags()


        return {
            'sites': items,
            'page': page,
            'per_page': per_page,
            'total': total,
            'total_pages': total_pages,
            'provincias': provincias,
            'tags': tags
        }

"""
    Mapa de filtros para la búsqueda de sitios históricos, linkea los nombres de los filtros 
    pasados del controller con el nombre de los metodos del builder, mantener consistente.
"""
FILTER_MAP = {
    'name': 'filter_by_name',
    'description': 'filter_by_description', 
    'search': 'filter_by_search',
    'city': 'filter_by_city',
    'province': 'filter_by_province',
    'tags_ids': 'filter_by_tags_ids',
    'tags': 'filter_by_tags',
    'lat': 'filter_by_lat',
    'lon': 'filter_by_lon',
    'state_of_conservation': 'filter_by_state_of_conservation',
    'visible': 'filter_by_visibility',
}
class SiteSearchService:
    """Service para la búsqueda de sitios históricos con múltiples filtros y paginación."""
    def __init__(self):
        self.query_builder = SiteQueryBuilder()

    def _basic_search(self, **filtros):
        for key, method_name in FILTER_MAP.items():
            if key in filtros and filtros[key]:
                method = getattr(self.query_builder, method_name)
                method(filtros[key])

        if filtros.get('date_from') or filtros.get('date_to'):
            self.query_builder.filter_by_date_range(
                filtros.get('date_from'),
                filtros.get('date_to')
            )

        if filtros.get('order_by'):
            self.query_builder.order_by(
                filtros.get('order_by'),
                descending=filtros.get('order_dir', 'desc') == 'desc'
            )

        if (radius := filtros.get('radius')) and (lat := filtros.get('lat')) and (lon := filtros.get('lon')):
            self.query_builder.filter_by_radius(
                radius,
                lat,
                lon
            )

    def search(self, **filtros):
        
        self._basic_search(**filtros)

        return self.query_builder.get_result(
            page=filtros.get('page'),
            per_page=filtros.get('per_page')
        )
    
