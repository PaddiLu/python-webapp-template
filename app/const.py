"""
Provides constants used across this app.
"""

from abc import ABC
from typing import final


@final
class directories(ABC):
    STATIC = 'static'
    TEMPLATES = 'templates'

@final
class env(ABC):
    """Names of environmental variables"""
    _APPNAME = 'WEBAPP'

    SAVEPATH = ''.join((_APPNAME, '_SAVE_PATH'))
