# Grupo38
- María Belén Balquinta
- Nahuel Máximo Buzzi
- Angel Gustavo Lee
- Franco Mansilla
- Lautaro Mastrangelo

<!-- Credenciales -->
email = admin@example.com
password = adminpass

<!-- otras credenciales -->
admin regular: user1@example.com / password1
usuarios estándar: user2@example.com / password2, user3@example.com / password3

<!-- comandos db -->
docker-compose up
docker compose exec flask sh
poetry run flask run --host=0.0.0.0 
poetry run flask reset-db && poetry run flask seed-db
<!-- RESET FORZADO cuando hay tablas de otras ramas -->
docker compose down -v --remove-orphans 
docker volume prune -f
<!-- nukear el proceso ocupando el puerto X-->
Get-NetTCPConnection -LocalPort 5000 | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }

<!-- credenciales pgAdmin web -->
admin@admin.com
admin

<!-- credenciales super admin -->
email = superadmin@admin.com
password= admin

<!-- darle a una rama el contenido de otra -->
git reset --hard <name>

<!-- modifique pyproject.toml. seguramertne necesiten ejecutar estos comandos -->
DENTRO DE LA CONSOLA QUE SALE AL EJECUTAR "docker compose exec flask sh" hay que poner poetry install, si pide lo del lock pongan ese comando y vuelvan a darle poetry install
^
poetry install
poetry lock

por las dudas de que les falle el docker, denlo de baja y vuelvan a levantarlo despues de correr build
docker-compose down
docker compose build --no-cache
docker compose up

<!-- cosas que tuve que instalar con pip install: -->
geoalchemy2
shapely
flask-jwt-extended
flask-cors

<!-- pruebas de la api, ignore -->
{
  "id": 10,
  "name": "Fortín San Martín",
  "brief_description": "Antiguo fortín militar...",
  "full_description": "Un antiguo fortín del siglo XVIII",
  "city": "Córdoba",
  "province": "Córdoba",
  "category": "AR",
  "lat": -31.4201,
  "lon": -64.1888,
  "tags": [
    "militar",
    "siglo-xviii"
  ],
  "state_of_conservation": "malo",
  "year_of_inauguration": "2024",
  "updated_at": "2024-06-20T09:15:00Z",
  "user_id": 5
}

{
    "user_email":"admin@example.com",
    "user_password":"adminpass"
}