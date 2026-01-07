from src.core.board.review import ReviewStatus
from src.core import auth, board

class RequestValidationService:
    """Servicio para validar parámetros de requests HTTP"""
    
    @staticmethod
    def safe_int(value, default):
        """Convierte un valor a entero de forma segura"""
        try:
            return int(value) if value else default
        except (ValueError, TypeError):
            return default
    
    @staticmethod
    def validate_pagination_params(page, per_page, max_per_page=100):
        """Valida y limita los parámetros de paginación"""
        validated_page = RequestValidationService.safe_int(page, 1)
        validated_per_page = RequestValidationService.safe_int(per_page, 25)
        
        validated_page = max(validated_page, 1)
        
        validated_per_page = min(max(validated_per_page, 1), max_per_page)
        
        return validated_page, validated_per_page

class UserVerificationService:
    def __init__(self):
        pass
    def verify_site_exist(self, site):
        return site is not None
    def verify_user_exist(self, user):
        return user is not None
    
    def verify_user_active(self, user):
        return user and user.activo

    def verify_credentials(self, email, password):
        user = auth.check_user(email, password)
        return user is not None

    def verify_super_admin(self, user):
        return user.is_super_admin if user else False

class AuthVerificationService:
    def __init__(self):
        pass

    def validate_args(self, **kwargs):
        if any(arg is None for arg in kwargs.values()):
            return False, "Todos los campos son obligatorios"
        return True, ""
    def validate_password(self, password):
        if len(password) < 8:
            return False, "La contraseña debe tener al menos 8 caracteres"
        return True, ""
    def validate_email(self, email):
        if "@" not in email or "." not in email:
            return False, "Ingresa un email válido"
        elif auth.find_user(email):
            return False, "El usuario ya existe"
        return True, ""
    def validate_confirm_password(self, password, confirm_password):
        if password != confirm_password:
            return False, "Las contraseñas no coinciden"
        return True, ""

    def validate_registration_data(self, email, name, last_name, password, confirm_password):
        """Retorna un diccionario con bool valid y el mensaje de error si lo hay."""
        validators = [
            self.validate_args(email=email, name=name, last_name=last_name, password=password, confirm_password=confirm_password),
            self.validate_email(email),
            self.validate_password(password),
            self.validate_confirm_password(password, confirm_password)
        ]
        for valid, message in validators:
            if not valid:
                return { "valid": False, "message": message }
        return { "valid": True }

    def validate_create_user_data(self, email, name, last_name, password, confirm_password, role):
        """Retorna un diccionario con bool valid y el mensaje de error si lo hay."""
        validators = [
            self.validate_args(email=email, name=name, last_name=last_name, password=password, confirm_password=confirm_password, role=role),
            self.validate_email(email),
            self.validate_password(password),
            self.validate_confirm_password(password, confirm_password)
        ]
        for valid, message in validators:
            if not valid:
                return { "valid": False, "message": message }
        return { "valid": True }
    
class SiteVerificationService:
    @staticmethod
    def site_exists(site):
        return site is not None
    
    @staticmethod
    def site_id_exists(site_id):
        from src.core import board
        return board.get_site_by_id(site_id) is not None

    @staticmethod
    def validate_site_create_data(data):
        """
        Validates historical site data from form or dictionary
        Returns (errors_list, processed_data)
        """
        errors = []
        required_fields = [
            ("name", "Nombre"),
            ("brief_description", "Resumen"),
            ("full_description", "Descripción completa"),
            ("city", "Ciudad"),
            ("province", "Provincia"),
            ("category", "Categoría"),
            ("state_of_conservation", "Estado de conservación"),
            ("year_of_inauguration", "Año de inauguración"),
            ("lat", "Latitud"),
            ("lon", "Longitud"),
        ]
        
        missing_fields = []
        for field_name, field_label in required_fields:
            if not data.get(field_name):
                missing_fields.append(field_label)
        
        if missing_fields:
            errors.append(f"Faltan campos obligatorios: {', '.join(missing_fields)}")
        
        year_of_inauguration = None
        if data.get('year_of_inauguration'):
            try:
                year_of_inauguration = int(data.get('year_of_inauguration'))
                from datetime import datetime
                current_year = datetime.now().year
                if year_of_inauguration > current_year:
                    errors.append(f"Año de inauguración no puede ser mayor a {current_year}")
            except (ValueError, TypeError):
                errors.append("Año de inauguración inválido")
                year_of_inauguration = None
        
        lat = lon = None
        if data.get('lat') and data.get('lon'):
            try:
                lat = float(data.get('lat'))
                lon = float(data.get('lon'))
            except (ValueError, TypeError):
                errors.append("Coordenadas inválidas")
                lat = lon = None
        
        tags = data.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
            
        tags_ids = data.get('tags_ids', [])
        if isinstance(tags_ids, str):
            tags_ids = [tags_ids]
        
        processed_data = {
            'name': data.get('name', ''),
            'brief_description': data.get('brief_description', ''),
            'full_description': data.get('full_description', ''),
            'city': data.get('city', ''),
            'province': data.get('province', ''),
            'year_of_inauguration': year_of_inauguration,
            'category': data.get('category', ''),
            'state_of_conservation': data.get('state_of_conservation', 'Bueno'),
            'lat': lat,
            'lon': lon,
            'tags': tags,
            'tags_ids': tags_ids
        }
        
        return errors, processed_data
    
class ReviewVerificationService:
    @staticmethod
    def review_exists(review):
        return review is not None

    @staticmethod
    def validate_review_filters(request_args):
        """Valida y procesa los filtros de reviews desde request.args"""
        page, per_page = RequestValidationService.validate_pagination_params(
            request_args.get('page'),
            request_args.get('per_page')
        )
        return {
            'state': request_args.get('state'),
            'site_id': request_args.get('site_id'),
            'rating': request_args.get('rating'),
            'user_email': request_args.get('user_email'),
            'date_from': request_args.get('date_from'),
            'date_to': request_args.get('date_to'),
            'order_by': request_args.get('order_by'),
            'order_dir': request_args.get('order_dir', 'desc'),
            'page': page,
            'per_page': per_page
        }

    @staticmethod
    def validate_reject_message(message):
        """
        returns a error message if invalid, else None
        """
        if message is None or message.strip() == "":
            return "El motivo de rechazo es obligatorio cuando se rechaza una reseña"
        elif len(message) > 200:
            return "El mensaje no puede exceder los 200 caracteres"
        return None

    @staticmethod
    def validate_review_data(data):
        """
        Validates review data from form or dictionary
        Returns list of errors (empty if valid)
        """
        errors = []
        required_fields = [
            ("rating", "Calificación"),
            ("content", "Contenido"),
            ("status", "Estado")
        ]
        
        missing_fields = []
        for field_name, field_label in required_fields:
            if data.get(field_name) is None:
                missing_fields.append(field_label)
        
        if missing_fields:
            errors.append(f"Faltan campos obligatorios: {', '.join(missing_fields)}")
        
        status_map = {
            'pending': 'PENDIENTE',
            'pendiente': 'PENDIENTE',
            'approved': 'APROBADA',
            'aprobada': 'APROBADA',
            'rejected': 'RECHAZADA',
            'rechazada': 'RECHAZADA',
        }
        status = str(data.get('status', '')).strip().lower()
        if status in status_map:
            data['status'] = status_map[status]

        if data.get('rating'):
            try:
                rating = float(data.get('rating'))
                if rating < 0.0 or rating > 5.0:
                    errors.append("La calificación debe estar entre 0.0 y 5.0")
            except (ValueError, TypeError):
                errors.append("Calificación inválida")
        
        content = data.get('content', '').strip()
        if not content:
            errors.append("El contenido no puede estar vacío")
        
        return errors
    
class FavoriteVerificationService:
    @staticmethod
    def verify_favorite(data):
        errors = []
        required_fields = [
            ("user_id", "ID de usuario"),
            ("site_id", "ID de sitio histórico")
        ]
        
        missing_fields = []
        for field_name, field_label in required_fields:
            if not data.get(field_name):
                missing_fields.append(field_label)
        
        if missing_fields:
            errors.append(f"Faltan campos obligatorios: {', '.join(missing_fields)}")
        
        user = auth.find_user_by_id(data.get("user_id"))
        site = board.get_site_by_id(data.get("site_id"))
        if not user:
            errors.append(f"Usuario con ID {data.get('user_id')} no encontrado")
        if not site:
            errors.append(f"Sitio con ID {data.get('site_id')} no encontrado")
        return errors
    

