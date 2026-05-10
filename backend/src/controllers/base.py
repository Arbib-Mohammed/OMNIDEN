from src.helpers.config import settings
from src.providers.factory import ProviderFactory

class BaseController:
    """
    Base Controller enforcing the DRY principle as per Architecture Rules.
    Initializes configuration and factory providers automatically for all controllers.
    """
    def __init__(self):
        self.settings = settings
        self.factory = ProviderFactory
