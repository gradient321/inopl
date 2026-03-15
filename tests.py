import unittest
from app import app, db, User

class TestApp(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:' # БД в памяти для теста
        self.app = app.test_client()
        with app.app_context():
            db.create_all()

    def test_user_creation(self):
        with app.app_context():
            user = User(username='test_user', first_name='Ivan', last_name='Ivanov', role='user')
            db.session.add(user)
            db.session.commit()
            self.assertEqual(User.query.count(), 1)
            self.assertEqual(User.query.first().username, 'test_user')

if __name__ == '__main__':
    unittest.main()
