from flask import Flask, send_from_directory
from flask_cors import CORS
from app.extensions import db, migrate
from app.config import Config
import os


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Инициализация расширений
    db.init_app(app)
    migrate.init_app(app, db)

    # Включение CORS для всех доменов
    CORS(app)

    # Регистрация Blueprint'ов (ПЕРЕНЕСИТЕ ЭТО ВЫШЕ фронтенд-маршрутов!)
    from app.routes.users import users_bp  # ← Импорт внутри функции!
    app.register_blueprint(users_bp, url_prefix='/api')

    # Health-check эндпоинт
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return {"status": "ok", "message": "Service is running"}, 200

    # --- ВСЯ МАГИЯ ИНТЕГРАЦИИ ФРОНТЕНДА НАЧИНАЕТСЯ ЗДЕСЬ ---
    # Путь к папке со собранным фронтендом
    FRONTEND_DIST_DIR = os.path.join(app.root_path, '..', 'frontend')

    # 1. Маршрут для отдачи статических файлов фронтенда (CSS, JS, изображения)
    @app.route('/static-frontend/<path:path>')
    def serve_static_frontend(path):
        return send_from_directory(os.path.join(FRONTEND_DIST_DIR), path)

    # 2. Маршрут для отдачи favicon
    @app.route('/favicon.ico')
    def serve_favicon():
        return send_from_directory(FRONTEND_DIST_DIR, 'favicon.ico')

    # 3. Главный маршрут: отдаем index.html для всех остальных путей (SPA)
    # Это позволяет Vue Router обрабатывать адреса типа /login, /feed и т.д.
#    @app.route('/', defaults={'path': ''})
#    @app.route('/<path:path>')
#    def serve_frontend(path):
#        # Если запрос начинается с /api, это API-вызов, пропускаем его
#        if path.startswith('api/'):
#            # Flask автоматически вернет 404, если эндпоинт не найден
#            return
#        # Иначе отдаем index.html, и Vue Router сам разберется с маршрутом
#        return send_from_directory(FRONTEND_DIST_DIR, 'index.html')

    # --- КОНЕЦ МАГИИ ИНТЕГРАЦИИ ФРОНТЕНДА ---

    return app