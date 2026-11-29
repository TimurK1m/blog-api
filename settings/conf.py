from decouple import config




SECRET_KEY = config("CRM_SECRET_KEY", cast=str)
ENV_ID = config("ENV_ID", cast=str)
BLOG_REDIS_URL = config ("BLOG_REDIS_URL", cast = str)