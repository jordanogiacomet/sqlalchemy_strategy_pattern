from abc import abstractmethod
import sqlalchemy as sa
from sqlalchemy import text
from pathlib import Path
from sqlalchemy.orm import Session, sessionmaker

class ConnectionStrategy():
    @abstractmethod
    def create_engine():
        pass

class SQLiteConnection(ConnectionStrategy):
    def __init__(self, filename = "banco.sqlite"):
        self._engine = None
        self._filename = filename
        
    
    def create_engine(self):
        arquivo_db = f'db/{self._filename}'
        
        folder = Path(arquivo_db).parent
        folder.mkdir(parents=True, exist_ok=True)
        
        conn_str = f'sqlite:///{arquivo_db}'
        self._engine = sa.create_engine(url=conn_str, echo=False, connect_args={
            "check_same_thread": False
        })
        return self._engine
        
class PostgreSQLConnection(ConnectionStrategy):
    def __init__(self):
        self._engine = None
    
    def create_engine(self):
        conn_str = "postgresql://postgres:12345@localhost:5432/picoles"
        self._engine = sa.create_engine(url=conn_str, echo=False)
        return self._engine

class Connection():
    def __init__(self, strategy: ConnectionStrategy) -> None:
        self._strategy = strategy
        self._session: Session = None
        self._engine = None
        
    def __create_engine(self) -> None:
        self._engine = self._strategy.create_engine()
         
    def create_session(self) -> Session:
        self.__create_engine()
        SessionLocal= sessionmaker(self._engine, expire_on_commit=False, class_=Session)      
        self._session = SessionLocal()
        return self._session
    
    def get_engine(self) -> sa.Engine:
        return self._engine
    
    def close(self):
        if self._session:
            self._session.close()
        

connection = Connection(SQLiteConnection())
connection.create_session()

engine = connection.get_engine()


class Operations:
    def __init__(self, table: str):
        self._table = table
        
    def create_table(self, **kwargs):
        columns = ", ".join(kwargs.values())
        statement = f"CREATE TABLE IF NOT EXISTS {self._table} ({columns})"
        with engine.connect() as conn:
            conn.execute(text(statement))
            conn.commit()  
            
    def insert_at_table(self, *args, **kwargs):
        columns = ", ".join(kwargs.values())
        statement = f"INSERT INTO {self._table} ({columns}) VALUES {args}"
        with engine.connect() as conn:
            conn.execute(text(statement))
            conn.commit()  
    
    def select_values(self, **kwargs):
        columns = ", ".join(kwargs.values())
        statement = f"SELECT {columns} FROM {self._table}"
        with engine.connect() as conn:
            result = conn.execute(text(statement))
            for row in result:
                print(row)

op = Operations('new_table')
op.create_table(column1='x', column2='y', column3='z')
op.insert_at_table(1, 2, column1='x', column2='y')
op.select_values(column1='x', column2='y', column3='z')