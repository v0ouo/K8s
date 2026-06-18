from app import create_app, db

app = create_app()

with app.app_context():
    db.drop_all()
    print("所有資料表已刪除。")
    
    db.create_all()
    print("✨ 空白資料表已重新建立完畢！")