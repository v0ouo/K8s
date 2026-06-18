from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from .models import db, User, Category, Task
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

api_bp = Blueprint('api', __name__)

# ==========================================
# 1. 使用者 API
# ==========================================
@api_bp.route('/users/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter_by(username=data.get('username')).first():
        return jsonify({'error': '帳號已存在'}), 400
        
    hashed_password = generate_password_hash(data.get('password'))
    new_user = User(username=data.get('username'), password_hash=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': '註冊成功', 'user_id': new_user.id}), 201

@api_bp.route('/users/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # 1. 去資料庫找這個帳號
    user = User.query.filter_by(username=username).first()
    
    # 2. 驗證帳號是否存在，以及密碼是否正確
    if user and check_password_hash(user.password_hash, password):
        # 3. 密碼正確！核發一張 Token，我們把 user_id 作為身分 (identity) 封裝進去
        # 注意：identity 建議轉成字串，這是 JWT 規範的好習慣
        access_token = create_access_token(identity=str(user.id))
        
        return jsonify({
            'message': '登入成功',
            'token': access_token,
            'username': user.username
        }), 200
        
    # 如果帳號不存在或密碼錯誤，統一回傳 401 錯誤
    return jsonify({'error': '帳號或密碼錯誤'}), 401

# ==========================================
# 2. 分類 API
# ==========================================
# 取得分類列表
@api_bp.route('/categories', methods=['GET'])
@jwt_required()
def get_categories():
    current_user_id = get_jwt_identity()
    # 只撈出該登入使用者的分類
    categories = Category.query.filter_by(user_id=current_user_id).all()
    return jsonify([{
        'id': c.id, 'name': c.name, 'color': c.color
    } for c in categories]), 200

# 建立新分類
@api_bp.route('/categories', methods=['POST'])
@jwt_required()
def create_category():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    new_cat = Category(
        user_id=current_user_id,
        name=data.get('name'),
        color=data.get('color', '#409EFF') # 沒選顏色就預設給一個藍色
    )
    db.session.add(new_cat)
    db.session.commit()
    return jsonify({'message': '分類建立成功', 'id': new_cat.id}), 201

# ==========================================
# 3. 任務 API (CRUD)
# ==========================================
@api_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()
    
    if 'title' in data: task.title = data['title']
    if 'description' in data: task.description = data['description']
    if 'status' in data: task.status = data['status']
    if 'category_id' in data: task.category_id = data['category_id']
    if 'due_date' in data: task.due_date = data['due_date']
    
    db.session.commit()
    return jsonify({'message': '任務更新成功'}), 200

@api_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': '任務刪除成功'}), 200

@api_bp.route('/tasks', methods=['GET'])
@jwt_required() # <--- 加上這個裝飾器，代表沒有 Token 的人會被直接擋在門外 (401)
def get_tasks():
    # 透過 get_jwt_identity() 解析出剛剛核發時塞進去的 user_id
    current_user_id = get_jwt_identity() 
    
    # 只能撈出 user_id 符合的任務 (完美隔離)
    tasks = Task.query.filter_by(user_id=current_user_id).order_by(Task.created_at.desc()).all()
    
    return jsonify([{
        'id': t.id,
        'category_id': t.category_id,
        'title': t.title,
        'description': t.description,
        'status': t.status,
        'due_date': t.due_date.isoformat() if t.due_date else None,
        'created_at': t.created_at.isoformat() if t.created_at else None
    } for t in tasks]), 200


# 新增任務
@api_bp.route('/tasks', methods=['POST'])
@jwt_required() # <--- 同樣加上門禁
def create_task():
    current_user_id = get_jwt_identity() # 抓出真實的 user_id
    data = request.get_json()
    
    new_task = Task(
        user_id=current_user_id, # <--- 替換掉原本的寫死值：data.get('user_id', 1)
        category_id=data.get('category_id'),
        title=data.get('title'),
        description=data.get('description', ''),
        status=data.get('status', 'pending'),
        due_date=data.get('due_date')
    )
    db.session.add(new_task)
    db.session.commit()
    return jsonify({'message': '任務建立成功', 'id': new_task.id}), 201