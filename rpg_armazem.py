import sqlite3

def criar_banco():
    conn = sqlite3.connect("rpg_armazem.db")
    cursor = conn.cursor()

    tabelas = ['armas', 'armaduras', 'itens', 'poções', 'consumiveis', 'espolios', 'mapas']
    for tabela in tabelas:
        cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS {tabela} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            quantidade_atual INTEGER NOT NULL,
            quantidade_total INTEGER NOT NULL,
            raridade TEXT NOT NULL
        );
        ''')
    conn.commit()
    conn.close()

# Executa a criação do banco
criar_banco()
