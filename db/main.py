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
        conn_str = "postgresql://postgres:12345@localhost:5432/banco_teste"
        self._engine = sa.create_engine(url=conn_str, echo=False)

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

with engine.connect() as conn:
    result = conn.execute(text("select 'hello world'"))
    print(result.all())
