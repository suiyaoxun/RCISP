from kgserver.app import app


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    with app.app_context():  # ← 关键！激活应用上下文
        from kgserver.models import User
        from kgserver.utilsql import db

        # 创建所有表
        db.create_all()

        # 插入默认用户（如果不存在）
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', password='123456')
            db.session.add(admin)
            db.session.commit()
            print("✅ 默认用户 admin 创建成功")

    # 启动服务器
    app.run(host='0.0.0.0', port=5000, debug=True)

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
