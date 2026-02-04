"""
Infinite Learning - Data Security Simulation
Flask Application with Database Encryption Layer
"""
import os
import secrets
import base64
from flask import Flask, jsonify, render_template

from models import db, Mahasiswa, Kegiatan
from routes import students_bp, activities_bp, demo_bp
from encryption import AESCrypto


def create_app():
    """Application factory."""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))
    
    # MySQL Database Configuration
    mysql_host = os.environ.get('MYSQL_HOST', 'localhost')
    mysql_user = os.environ.get('MYSQL_USER', 'il_user')
    mysql_password = os.environ.get('MYSQL_PASSWORD', 'SecurePass123!')
    mysql_db = os.environ.get('MYSQL_DATABASE', 'infinite_learning')
    
    app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql://{mysql_user}:{mysql_password}@{mysql_host}/{mysql_db}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    db.init_app(app)
    
    # Register blueprints
    app.register_blueprint(students_bp, url_prefix='/api/students')
    app.register_blueprint(activities_bp, url_prefix='/api/activities')
    app.register_blueprint(demo_bp, url_prefix='/demo')
    
    # Create tables
    with app.app_context():
        db.create_all()
        seed_demo_data()
    
    # Root routes
    @app.route('/')
    def index():
        """Home page with API documentation."""
        return render_template('index.html')
    
    @app.route('/health')
    def health():
        """Health check endpoint."""
        return jsonify({
            'status': 'healthy',
            'service': 'Infinite Learning Data Security API',
            'encryption': 'AES-256-GCM enabled'
        })
    
    @app.route('/api')
    def api_info():
        """API information and available endpoints."""
        return jsonify({
            'service': 'Infinite Learning Data Security Simulation',
            'version': '1.0.0',
            'encryption_layers': {
                'in_transit': 'TLS 1.3 (via Nginx)',
                'database': 'AES-256-GCM (application level)',
                'at_rest': 'Encrypted Docker Volume (simulates LUKS/VeraCrypt)'
            },
            'endpoints': {
                'students': {
                    'list': 'GET /api/students',
                    'list_raw': 'GET /api/students/raw (encrypted data)',
                    'get': 'GET /api/students/<id>',
                    'get_raw': 'GET /api/students/<id>/raw',
                    'create': 'POST /api/students',
                    'update': 'PUT /api/students/<id>',
                    'delete': 'DELETE /api/students/<id>'
                },
                'activities': {
                    'list': 'GET /api/activities',
                    'list_raw': 'GET /api/activities/raw',
                    'by_student': 'GET /api/activities/student/<id>',
                    'create': 'POST /api/activities',
                    'update': 'PUT /api/activities/<id>',
                    'delete': 'DELETE /api/activities/<id>'
                },
                'demo': {
                    'home': 'GET /demo',
                    'database_encryption': 'GET /demo/encryption',
                    'transit_encryption': 'GET /demo/transit',
                    'at_rest_encryption': 'GET /demo/at-rest',
                    'full_flow': 'GET /demo/full-flow',
                    'compare_views': 'GET /demo/compare'
                }
            }
        })
    
    return app


def seed_demo_data():
    """Seed database with demo data if empty."""
    if Mahasiswa.query.count() == 0:
        from datetime import date
        from encryption import encrypt_field
        
        # Demo students
        demo_students = [
            {'nama': 'Ahmad Fauzi', 'nim': '2024001', 'email': 'ahmad.fauzi@il.id', 'program': 'Studi Independen'},
            {'nama': 'Siti Nurhaliza', 'nim': '2024002', 'email': 'siti.nurhaliza@il.id', 'program': 'MSIB Batch 7'},
            {'nama': 'Budi Santoso', 'nim': '2024003', 'email': 'budi.santoso@il.id', 'program': 'Kampus Merdeka'},
        ]
        
        for s_data in demo_students:
            student = Mahasiswa(
                nama=s_data['nama'],
                nim=s_data['nim'],
                email=s_data['email'],
                program=s_data['program']
            )
            student.encrypt_fields()
            db.session.add(student)
        
        db.session.commit()
        
        # Demo activities
        students = Mahasiswa.query.all()
        if students:
            activities = [
                {'mahasiswa_id': students[0].id, 'nama_kegiatan': 'Workshop Cybersecurity', 
                 'tanggal_mulai': date(2024, 1, 15), 'status': 'Selesai',
                 'deskripsi': 'Mengikuti workshop keamanan siber tentang enkripsi dan protokol TLS'},
                {'mahasiswa_id': students[1].id, 'nama_kegiatan': 'Bootcamp Data Science', 
                 'tanggal_mulai': date(2024, 2, 1), 'status': 'Aktif',
                 'deskripsi': 'Program bootcamp intensif data science dan machine learning'},
            ]
            
            for a_data in activities:
                activity = Kegiatan(**a_data)
                activity.encrypt_fields()
                db.session.add(activity)
            
            db.session.commit()
        
        print("[INFO] Demo data seeded successfully")


# Application entry point
app = create_app()

if __name__ == '__main__':
    # Generate encryption key if not set
    if not os.environ.get('ENCRYPTION_KEY'):
        key = AESCrypto.generate_key()
        os.environ['ENCRYPTION_KEY'] = key
        print(f"[WARNING] Generated new ENCRYPTION_KEY: {key}")
        print("[WARNING] Add this to .env to persist encrypted data!")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
