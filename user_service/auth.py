from flask_login import LoginManager

import models

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message = None


# only super users can be logged in to this service
@login_manager.user_loader
def load_user(user_id):
    user = models.User.get(int(user_id))
    if user is None or not user.is_superuser:
        return None

    return user
