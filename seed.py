from app import app, db, User, Distro

def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()
        
        # Создаем админа
        admin = User(username='admin', password='1234')
        db.session.add(admin)
        
        # Добавляем реальный дистрибутив Arch
        arch = Distro(
            name="Arch Linux",
            logo_url="https://upload.wikimedia.org/wikipedia/commons/thumb/a/a5/Arch_Linux_logo.svg/512px-Arch_Linux_logo.svg.png",
            short_desc="Дистрибутив GNU/Linux, ориентированный на опытных пользователей.",
            full_desc="Arch Linux придерживается принципа KISS. Система поставляется пустой, пользователь сам собирает её через терминал.",
            package_type="Pacman", desktop_env="Custom", website="https://archlinux.org"
        )
        db.session.add(arch)
        db.session.commit()
        print("База создана. Админ: admin / 1234")

if __name__ == "__main__": seed()