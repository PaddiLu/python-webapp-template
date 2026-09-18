"""
Provides paths to files and directories.
"""

from os import environ, path

from . import const


ROOT = path.normpath (path.join(path.dirname(__file__), '..'))
STATIC = path.join (ROOT, const.directories.STATIC)
TEMPLATES = path.join (ROOT, const.directories.TEMPLATES)

SAVE_DIR = environ.get(const.env.SAVEPATH, ROOT)
DATABASE = path.join(SAVE_DIR,const.sql.FILENAME)
