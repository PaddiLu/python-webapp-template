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

@final
class sql(ABC):
    FILENAME = 'database.db'

    COLUMNS_ALL = ('*',)

    COUNT_ROWS = 'SELECT COUNT(*) FROM %(table)s'
    DELETE = 'DELETE FROM %(table)s'
    VERIFY_EXISTS = 'SELECT EXISTS (%s)'
    INSERT = 'INSERT INTO %(table)s (%(fields)s) VALUES (%(values)s)'
    SELECT = 'SELECT %(fields)s FROM %(table)s'
    UPDATE = 'UPDATE %(table)s SET %(changes)s'

    FILTER_ID = 'id = %i'
    LIMIT = 'LIMIT %i'
    OFFSET = 'OFFSET %i'