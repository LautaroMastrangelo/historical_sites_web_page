from src.core import board
from src.core import auth
from datetime import date
from src.core import tag


def run():
    board.create_feature_flag(
        name="admin_maintenance_mode",
        description="Enable or disable maintenance mode for admin users",
    )
    board.create_feature_flag(
        name="portal_maintenance_mode",
        description="Enable or disable maintenance mode for portal users",
    )
    board.create_feature_flag(
        name="reviews_disabled",
        description="Enable or disable reviews for users",
    )
    issue1 = board.create_issue(
        title="First Issue",
        description="Description for issue 1",
        email="user1@example.com",
        lat=-34.9226,
        lon=-57.9561,
    )

    issue2 = board.create_issue(
        title="Second Issue",
        description="Description for issue 2",
        email="user2@example.com",
        lat=-34.9085,
        lon=-57.9319,
    )

    issue3 = board.create_issue(
        title="Third Issue",
        description="Description for issue 3",
        email="user3@example.com",
        lat=-34.9216,
        lon=-57.9545,
    )

    print(f"Created issues: {issue1},\n {issue2},\n {issue3}")

    user1 = auth.create_user(
        email="user1@example.com",
        password="password1",
        name="User",
        last_name="One",
        role="ADMIN",
    )
    user2 = auth.create_user(
        email="user2@example.com",
        password="password2",
        name="User",
        last_name="Two",
        role="STANDARD",
    )
    user3 = auth.create_user(
        email="user3@example.com",
        password="password3",
        name="User",
        last_name="Three",
        role="STANDARD",
    )

    admin_user = auth.create_user(
        email="admin@example.com",
        password="adminpass",
        name="Admin",
        last_name="User",
        is_super_admin=True,
    )

    board.assign_user(issue1, user1)
    board.assign_user(issue2, user2)
    board.assign_user(issue3, user3)
    print(f"Created users: {user1},\n {user2},\n {user3},\n {admin_user}")

    label1 = board.create_label(name="bug", color="red")
    label2 = board.create_label(name="feature", color="blue")
    label3 = board.create_label(name="documentation", color="green")
    label4 = board.create_label(name="TODO", color="yellow")

    board.assign_labels(issue1, [label1, label4])
    board.assign_labels(issue2, [label2, label4])
    board.assign_labels(issue3, [label3, label4])
    print(f"Created labels: {label1},\n {label2},\n {label3},\n {label4}")

    tag1 = tag.create_tag(name="urgent")
    tag2 = tag.create_tag(name="low priority")
    tag3 = tag.create_tag(name="in prógress")
    tag4 = tag.create_tag(name="review")
    print(f"Created tags: {tag1},\n {tag2},\n {tag3},\n {tag4}")

    site1 = board.create_historical_site(
        name="Palacio de la Legislatura",
        brief_description="Edificio histórico representativo",
        full_description="Palacio de la Legislatura de la Provincia de Buenos Aires, ejemplo.",
        city="La Plata",
        province="Buenos Aires",
        lat=-34.9226,
        lon=-57.9561,
        state_of_conservation="Bueno",
        year_of_inauguration=1880,
        category="Government",
        registration_date=date.today(),
        visible=True,
    )
    site2 = board.create_historical_site(
        name="Museo de Ciencias Naturales",
        brief_description="Museo con colección histórica",
        full_description="Museo de Ciencias Naturales, ejemplo.",
        city="La Plata",
        province="Buenos Aires",
        lat=-34.9085,
        lon=-57.9319,
        state_of_conservation="Regular",
        year_of_inauguration=1900,
        category="Museum",
        registration_date=date.today(),
        visible=True,
    )

    site3 = board.create_historical_site(
        name="Catedral de La Plata",
        brief_description="Imponente catedral neogótica",
        full_description="Catedral de La Plata, construcción neogótica comenzada en 1884, es uno de los símbolos más reconocibles de la ciudad.",
        city="Cordoba",
        province="Cordoba",
        lat=-34.9216,
        lon=-57.9545,
        state_of_conservation="Excelente",
        year_of_inauguration=1932,
        category="Religious",
        registration_date=date.today(),
        visible=True,
    )
    
    site4 = board.create_historical_site(
        name="Casa de Gobierno",
        brief_description="Sede del poder ejecutivo provincial",
        full_description="Casa de Gobierno de la Provincia de Buenos Aires, edificio de estilo francés construido a finales del siglo XIX.",
        city="La Plata",
        province="Buenos Aires",
        lat=-34.9214,
        lon=-57.9544,
        state_of_conservation="Bueno",
        year_of_inauguration=1890,
        category="Government",
        registration_date=date.today(),
        visible=True,
    )
    
    site5 = board.create_historical_site(
        name="Teatro Argentino",
        brief_description="Principal teatro de la ciudad",
        full_description="Teatro Argentino de La Plata, reconstruido tras el incendio de 1977, es el principal centro cultural de la ciudad.",
        city="La Plata",
        province="Buenos Aires",
        lat=-34.9205,
        lon=-57.9536,
        state_of_conservation="Excelente",
        year_of_inauguration=1999,
        category="Cultural",
        registration_date=date.today(),
        visible=True,
    )

    board.assign_tags_to_site(site1, [tag1, tag3])
    board.assign_tags_to_site(site2, [tag2, tag4])
    board.assign_tags_to_site(site3, [tag1, tag4])
    board.assign_tags_to_site(site4, [tag2, tag3])
    board.assign_tags_to_site(site5, [tag1, tag2])

    print(f"Created historical sites: {site1}, {site2}, {site3}, {site4}, {site5}")

    review1 = board.create_review(
        user_id=1,
        site_id=1,
        rating=4.5,
        content="Muy lindo lugar, bien conservado y con buena información.",
        status="APROBADA",
    )
    review2 = board.create_review(
        user_id=1,
        site_id=1,
        rating=3.0,
        content="Interesante pero esperaba más salas abiertas.",
        status="PENDIENTE",
    )
    review3 = board.create_review(
        user_id=1,
        site_id=1,
        rating=2.0,
        content="El lugar estaba muy sucio y mal mantenido. No lo recomiendo para nada.",
        status="RECHAZADA",
    )
    review4 = board.create_review(
        user_id=1,
        site_id=1,
        rating=5.0,
        content="¡Excelente! Una joya histórica que todos deberían visitar. Los guías son muy conocedores.",
        status="PENDIENTE",
    )
    review5 = board.create_review(
        user_id=1,
        site_id=1,
        rating=1.0,
        content="Mala experiencia. Personal poco amable y horarios no respetados.",
        status="PENDIENTE",
    )