"""
Student CRUD API Routes with Encryption Demo
"""
from flask import Blueprint, request, jsonify
from models import db, Mahasiswa
from encryption import encrypt_field, decrypt_field

students_bp = Blueprint('students', __name__)


@students_bp.route('/', methods=['GET'])
def list_students():
    """List all students (decrypted)."""
    students = Mahasiswa.query.all()
    return jsonify({
        'success': True,
        'data': [s.to_dict(decrypt=True) for s in students],
        'encryption_note': 'Data ditampilkan sudah ter-dekripsi'
    })


@students_bp.route('/raw', methods=['GET'])
def list_students_raw():
    """List all students with encrypted data (as stored in DB)."""
    students = Mahasiswa.query.all()
    return jsonify({
        'success': True,
        'data': [s.to_dict_raw() for s in students],
        'encryption_note': 'Data ditampilkan SEPERTI tersimpan di database (terenkripsi)'
    })


@students_bp.route('/<int:id>', methods=['GET'])
def get_student(id):
    """Get single student by ID (decrypted)."""
    student = Mahasiswa.query.get_or_404(id)
    return jsonify({
        'success': True,
        'data': student.to_dict(decrypt=True)
    })


@students_bp.route('/<int:id>/raw', methods=['GET'])
def get_student_raw(id):
    """Get single student with encrypted data (as stored in DB)."""
    student = Mahasiswa.query.get_or_404(id)
    return jsonify({
        'success': True,
        'data': student.to_dict_raw(),
        'encryption_note': 'Ini adalah data terenkripsi yang tersimpan di MySQL'
    })


@students_bp.route('/', methods=['POST'])
def create_student():
    """
    Create new student.
    Sensitive fields (nama, nim, email) are automatically encrypted before storage.
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400
    
    required_fields = ['nama', 'nim', 'email', 'program']
    for field in required_fields:
        if field not in data:
            return jsonify({'success': False, 'error': f'Missing field: {field}'}), 400
    
    # Create student - encryption happens automatically
    student = Mahasiswa(
        nama=data['nama'],
        nim=data['nim'],
        email=data['email'],
        program=data['program']
    )
    
    # Encrypt sensitive fields before saving
    student.encrypt_fields()
    
    db.session.add(student)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Mahasiswa berhasil ditambahkan dengan data terenkripsi',
        'data': student.to_dict(decrypt=True),
        'encrypted_preview': {
            'nama_encrypted': student.nama[:50] + '...' if len(student.nama) > 50 else student.nama,
            'nim_encrypted': student.nim[:50] + '...' if len(student.nim) > 50 else student.nim,
        }
    }), 201


@students_bp.route('/<int:id>', methods=['PUT'])
def update_student(id):
    """Update student. Sensitive fields are re-encrypted."""
    student = Mahasiswa.query.get_or_404(id)
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400
    
    # Update fields
    if 'nama' in data:
        student.nama = data['nama']
    if 'nim' in data:
        student.nim = data['nim']
    if 'email' in data:
        student.email = data['email']
    if 'program' in data:
        student.program = data['program']
    
    # Re-encrypt sensitive fields
    student.encrypt_fields()
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Mahasiswa berhasil diupdate',
        'data': student.to_dict(decrypt=True)
    })


@students_bp.route('/<int:id>', methods=['DELETE'])
def delete_student(id):
    """Delete student and all related activities."""
    student = Mahasiswa.query.get_or_404(id)
    
    db.session.delete(student)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Mahasiswa ID {id} berhasil dihapus'
    })
