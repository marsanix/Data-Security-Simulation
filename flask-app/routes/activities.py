"""
Activity CRUD API Routes
"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from models import db, Kegiatan, Mahasiswa

activities_bp = Blueprint('activities', __name__)


@activities_bp.route('/', methods=['GET'])
def list_activities():
    """List all activities (decrypted)."""
    activities = Kegiatan.query.all()
    return jsonify({
        'success': True,
        'data': [a.to_dict(decrypt=True) for a in activities]
    })


@activities_bp.route('/raw', methods=['GET'])
def list_activities_raw():
    """List all activities with encrypted data."""
    activities = Kegiatan.query.all()
    return jsonify({
        'success': True,
        'data': [a.to_dict_raw() for a in activities],
        'encryption_note': 'Field deskripsi ditampilkan dalam bentuk terenkripsi'
    })


@activities_bp.route('/student/<int:mahasiswa_id>', methods=['GET'])
def list_student_activities(mahasiswa_id):
    """List activities for a specific student."""
    student = Mahasiswa.query.get_or_404(mahasiswa_id)
    activities = Kegiatan.query.filter_by(mahasiswa_id=mahasiswa_id).all()
    
    return jsonify({
        'success': True,
        'mahasiswa': student.to_dict(decrypt=True),
        'kegiatan': [a.to_dict(decrypt=True) for a in activities]
    })


@activities_bp.route('/', methods=['POST'])
def create_activity():
    """Create new activity for a student."""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400
    
    required_fields = ['mahasiswa_id', 'nama_kegiatan', 'tanggal_mulai']
    for field in required_fields:
        if field not in data:
            return jsonify({'success': False, 'error': f'Missing field: {field}'}), 400
    
    # Verify student exists
    student = Mahasiswa.query.get(data['mahasiswa_id'])
    if not student:
        return jsonify({'success': False, 'error': 'Mahasiswa tidak ditemukan'}), 404
    
    # Parse dates
    try:
        tanggal_mulai = datetime.strptime(data['tanggal_mulai'], '%Y-%m-%d').date()
        tanggal_selesai = None
        if data.get('tanggal_selesai'):
            tanggal_selesai = datetime.strptime(data['tanggal_selesai'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'success': False, 'error': 'Format tanggal harus YYYY-MM-DD'}), 400
    
    # Create activity
    activity = Kegiatan(
        mahasiswa_id=data['mahasiswa_id'],
        nama_kegiatan=data['nama_kegiatan'],
        tanggal_mulai=tanggal_mulai,
        tanggal_selesai=tanggal_selesai,
        status=data.get('status', 'Aktif'),
        deskripsi=data.get('deskripsi', '')
    )
    
    # Encrypt sensitive fields
    activity.encrypt_fields()
    
    db.session.add(activity)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Kegiatan berhasil ditambahkan',
        'data': activity.to_dict(decrypt=True)
    }), 201


@activities_bp.route('/<int:id>', methods=['PUT'])
def update_activity(id):
    """Update activity."""
    activity = Kegiatan.query.get_or_404(id)
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400
    
    if 'nama_kegiatan' in data:
        activity.nama_kegiatan = data['nama_kegiatan']
    if 'status' in data:
        activity.status = data['status']
    if 'deskripsi' in data:
        activity.deskripsi = data['deskripsi']
    if 'tanggal_mulai' in data:
        activity.tanggal_mulai = datetime.strptime(data['tanggal_mulai'], '%Y-%m-%d').date()
    if 'tanggal_selesai' in data:
        activity.tanggal_selesai = datetime.strptime(data['tanggal_selesai'], '%Y-%m-%d').date()
    
    activity.encrypt_fields()
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Kegiatan berhasil diupdate',
        'data': activity.to_dict(decrypt=True)
    })


@activities_bp.route('/<int:id>', methods=['DELETE'])
def delete_activity(id):
    """Delete activity."""
    activity = Kegiatan.query.get_or_404(id)
    
    db.session.delete(activity)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Kegiatan ID {id} berhasil dihapus'
    })
