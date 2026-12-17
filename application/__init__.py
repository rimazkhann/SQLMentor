import secrets
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from flask_wtf.csrf import CSRFError
from config import Config
from .extensions import db,login,csrf
from .models import User
from .services.ontology_service import OntologyService
from .services.query_evaluator import QueryEvaluator
from .services.tutoring import Tutor
from database.init_db import initialise

def create_app(overrides=None):
    app=Flask(__name__); app.config.from_object(Config)
    if overrides: app.config.update(overrides)
    Path(app.instance_path).mkdir(exist_ok=True)
    if not app.config.get('SECRET_KEY'):
        secret=Path(app.instance_path)/'.session-key'
        if not secret.exists(): secret.write_text(secrets.token_hex(32))
        app.config['SECRET_KEY']=secret.read_text().strip()
    db.init_app(app); login.init_app(app); csrf.init_app(app); login.login_view='web.login_page'
    @login.user_loader
    def load_user(uid): return db.session.get(User,int(uid))
    @login.unauthorized_handler
    def unauthorized():
        if request.path.startswith('/api/'): return jsonify(error='Authentication required'),401
        from flask import redirect,url_for
        return redirect(url_for('web.login_page'))
    try: o=OntologyService(app.config['ONTOLOGY_PATH'],app.config['HERMIT'])
    except RuntimeError as exc:
        app.logger.error(str(exc)); app.config['STARTUP_ERROR']=str(exc); o=None
    app.extensions['ontology']=o
    p=Path(app.config['PRACTICE_PATH']); initialise(p)
    variant=p.with_name(p.stem+'_validation.db'); initialise(variant,1)
    evaluator=QueryEvaluator([p,variant]); app.extensions['evaluator']=evaluator
    if o: app.extensions['tutor']=Tutor(o,evaluator)
    with app.app_context(): db.create_all()
    from .routes import web
    app.register_blueprint(web)
    @app.before_request
    def unavailable():
        if not o and request.endpoint!='static': return render_template('error.html',code=503,message='The ontology could not be loaded. Check the server log and ONTOLOGY_PATH.'),503
    @app.errorhandler(CSRFError)
    def csrf_error(e):
        if request.path.startswith('/api/'): return jsonify(error='CSRF token missing or expired. Reload the page.'),400
        return render_template('error.html',code=400,message='Your form expired. Reload the page and try again.'),400
    for status in (400,403,404,500):
        def handler(e,code=status):
            if request.path.startswith('/api/'): return jsonify(error=str(e)),code
            return render_template('error.html',code=code,message=str(e)),code
        app.register_error_handler(status,handler)
    @app.after_request
    def headers(response):
        response.headers['X-Content-Type-Options']='nosniff'; response.headers['X-Frame-Options']='DENY'
        response.headers['Referrer-Policy']='same-origin'
        if request.path.startswith('/api/') or request.path not in ('/','/about','/how-it-works'): response.headers['Cache-Control']='no-store'
        return response
    @app.context_processor
    def common(): return {'ontology':o,'nav_concepts':o.path() if o else []}
    return app
