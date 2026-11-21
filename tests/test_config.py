''''from app.core.config import APP_NAME, ENVIRONMENT, DEBUG, APP_ENV, AI_API_KEY

print(APP_NAME)
print(APP_ENV)
print(ENVIRONMENT)
print(DEBUG)
print(AI_API_KEY)'''


# Now we are importing one object instaed of multiple objects from the config.py file. This is a better approach because it makes the code cleaner and easier to read.
from app.core.config import settings

print(settings.app_name)
print(settings.app_env)
print(settings.debug)
print(settings.ai_api_key)

print(type(settings.debug))

assert settings.groq_api_key
print(bool(settings.groq_api_key))
