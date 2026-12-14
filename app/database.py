"""Contains functions for interacting with a single database file."""

from collections.abc import Iterable
import sqlite3

from . import const, paths

class SqliteDatabase():

    @staticmethod
    def _combine_filters(*filters:str) -> str:
        print (filters)
        if len(filters) > 1:
            where = ' AND '.join((f'({filter})' for filter in filters))
            return f' WHERE {where}'
        elif filters:
            return f' WHERE {filters[0]}'
        else:
            return ''
    
    @staticmethod
    def _combine_limit_offset(limit: int, offset: int) -> str:
        if not limit:
            return ''
        retlist = ['', const.sql.LIMIT % limit]
        if offset:
            retlist.append(const.sql.OFFSET % offset)
        return ' '.join(retlist)
    
    @classmethod
    def _selectquery(cls, table: str, filters: Iterable = (), columns: Iterable = const.sql.COLUMNS_ALL, limit: int = 0, offset: int = 0) -> str:
        query_inserts = {
            'table': table,
            'fields': ', '.join(columns)
        }
        print('query_inserts =',query_inserts)
        return ''.join((
            const.sql.SELECT,
            cls._combine_filters(*filters),
            cls._combine_limit_offset(limit, offset),
        )) % query_inserts

    def __init__(self, path = paths.DATABASE):
        self.path = path

    def __repr__(self) -> str:
        return f'{self.__class__.__name__}({repr(self.path)})'

    def insert_multiple(self, table: str, *values_dicts: dict) -> list[int]:
        """
        Adds new entries to the given database table
        and fills them with the given values.

        Returns the IDs of the new rows.
        """
        queries = []
        for values in values_dicts:
            query_inserts = {
                'table': str(table),
                'fields': ', '.join(values.keys()),
                'values': ', '.join(['?'] * len(values)),
            }
            queries.append((const.sql.INSERT % query_inserts, values.values()))
        
        retval = []
        with sqlite3.connect(self.path) as conn:
            cursor = conn.cursor()
            for query, values in queries:
                cursor.execute(query, values)
                retval.append(cursor.lastrowid)
            conn.commit()
            return retval

    def insert(self, table: str, **values) -> int:
        """
        Adds a new entry to the given database table
        and fills it with the given values.

        Returns the ID of the new row.
        """
        query_inserts = {
            'table': str(table),
            'fields': ', '.join(values.keys()),
            'values': ', '.join(['?'] * len(values)),
        }
        query = const.sql.INSERT % query_inserts

        with sqlite3.connect(self.path) as conn:
            cursor = conn.cursor()
            cursor.execute(query, values.values())
            conn.commit()
            return cursor.lastrowid

    def update(self, table: str, *filters: str, **values) -> int:
        """
        Modifies table rows in the database
        which match the given filters
        by applying the given values.

        Returns the number of matching rows.
        """
        query_inserts = {
            'table': table,
            'changes': ', '.join((
                f'{key} = ?' for key in values.keys()
            )),
        }
        query = ''.join((
            const.sql.UPDATE,
            self._combine_filters(*filters),
        )) % query_inserts

        with sqlite3.connect(self.path) as conn:
            cursor = conn.cursor()
            cursor.execute(query, tuple(values.values()))
            conn.commit()
            return cursor.rowcount

    def update_id(self, table: str, id: int, **values) -> bool:
        """
        Modifies a table row in the database
        identified by table and ID
        by applying the given values.
        Does nothing if no such row exists.

        Returns whether the row exists.
        """
        return bool(self.update(table, const.sql.FILTER_ID % id, **values))

    def fetch(self, table: str, *filters: str, columns: Iterable = const.sql.COLUMNS_ALL, limit: int = 0, offset: int = 0) -> list[sqlite3.Row]:
        """
        Returns the specified columns
        of every matching row in the given database table.
        Defaults to all columns.
        """
        query = self._selectquery(
            table = table, filters = filters, columns = columns, 
            limit = limit, offset = offset,
        )
        print (query)

        with sqlite3.connect(self.path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query)
            return cursor.fetchall()

    def fetchone(self, table: str, *filters, columns: Iterable = const.sql.COLUMNS_ALL, offset: int = 0) -> sqlite3.Row | None:
        """
        Returns the specified columns
        of the first matching row in the given database table.
        Returns None if no matching row exists.
        Defaults to all columns.
        """
        query = self._selectquery(
            table = table, filters = filters, columns = columns, 
            limit = 1, offset = offset,
        )

        with sqlite3.connect(self.path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query)
            return cursor.fetchone()

    def fetch_id(self, table: str, id: int, columns: Iterable = const.sql.COLUMNS_ALL) -> sqlite3.Row | None:
        """
        Returns the specified columns
        of the row identified by table and ID.
        Returns None if no matching row exists.
        Defaults to all columns.
        """
        return self.fetchone(table, columns, const.sql.FILTER_ID % id)

    def count(self, table: str, *filters: str) -> int:
        """
        Returns the number of matching rows
        in the given database table.
        """
        query_inserts = {
            'table': str(table),
        }
        query = ''.join((
            const.sql.COUNT_ROWS,
            self._combine_filters(*filters),
        )) % query_inserts

        with sqlite3.connect(self.path) as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            return cursor.fetchone()[0]

    def exists(self, table: str, *filters: str) -> bool:
        """
        Returns whether a matching row exists
        in the given database table.
        """
        print (filters)
        query = const.sql.VERIFY_EXISTS % self._selectquery(
            table = table, filters = filters, limit = 1,
        )

        with sqlite3.connect(self.path) as conn:
            cursor = conn.cursor()
            print (query)
            cursor.execute(query)
            return bool(cursor.fetchone()[0])

    def exists_id(self, table: str, id: int) -> bool:
        """
        Returns whether the row
        identified by table and id exists.
        """
        return self.exists(table, const.sql.FILTER_ID % id)

    def filter_values(self, table: str, existing: bool, columns: Iterable, values: Iterable):
        if not values: return ()
        if '*' in columns: raise sqlite3.OperationalError('Cannot filter "*"')

        filtered_values = list()
        filterstr = ' OR '.join((f'{col}="%s"' for col in columns))
        print ('filterstr =', filterstr)
        query = const.sql.VERIFY_EXISTS % self._selectquery(
            table = table, filters = (filterstr,), limit = 1,
        )
        print(query)

        """with sqlite3.connect(self.path) as conn:
            cursor = conn.cursor()
            for value in values:
                cursor.execute(query % value)
                if bool(cursor.fetchone()[0]) == existing:
                    filtered_values.append(value)
        return filtered_values"""

    def delete(self, table: str, *filters: str) -> int:
        """
        Deletes rows from the given database table
        which match the given filters.

        Returns the number of rows deleted.
        """

        query_inserts = {
            'table': str(table),
        }
        query = ''.join((
            const.sql.DELETE,
            self._combine_filters(*filters),
        )) % query_inserts

        with sqlite3.connect(self.path) as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            conn.commit()
            return cursor.rowcount

    def delete_id(self, table: str, id: int) -> bool:
        """
        Deletes a table row from the database
        identified by table and ID.
        Does nothing if no such row exists.

        Returns whether the row existed and was deleted.
        """
        return bool(self.delete(table, const.sql.FILTER_ID % id))
