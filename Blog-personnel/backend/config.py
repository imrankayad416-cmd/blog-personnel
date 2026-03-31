class Config:
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:@localhost/blog_personnel'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = 'secret123'