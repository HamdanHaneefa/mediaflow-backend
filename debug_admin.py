from app.core.database import SessionLocal
from app.models.crm import User
from app.core.security import verify_password

db = SessionLocal()
u = db.query(User).filter(User.email == 'admin@mediaflow.com').first()
if u:
    print(f'Hash: {u.hashed_password}')
    print(f'Matches admin123? {verify_password("admin123", u.hashed_password)}')
else:
    print('No user')
