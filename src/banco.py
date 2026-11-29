import sqlite3


def conectar_banco(caminho="data/fornecedores.db"):
    return sqlite3.connect(caminho)


def criar_tabelas(conexao):

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS fornecedores (
            cnpj TEXT PRIMARY KEY NOT NULL,
            razao_social TEXT,
            municipio TEXT,
            uf TEXT,
            situacao_cadastral TEXT,
            data_abertura TEXT,
            atividade_economica TEXT,
            ultima_consulta_sucesso TEXT
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS processamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cnpj_original TEXT,
            cnpj_padronizado TEXT,
            categoria_informada TEXT,
            status_http INTEGER,
            status_processamento TEXT,
            motivo_erro TEXT,
            data_consulta TEXT,
            tentativas INTEGER
        )
    """)

    conexao.commit()


def salvar_fornecedor(conexao, registro):

    if registro["status_processamento"] != "sucesso":
        return

    cnpj = registro["cnpj_padronizado"]

    fornecedor = conexao.execute(
        "SELECT cnpj FROM fornecedores WHERE cnpj = ?",
        (cnpj,)
    ).fetchone()

    if fornecedor:

        conexao.execute("""
            UPDATE fornecedores
            SET razao_social = ?,
                municipio = ?,
                uf = ?,
                situacao_cadastral = ?,
                data_abertura = ?,
                atividade_economica = ?,
                ultima_consulta_sucesso = ?
            WHERE cnpj = ?
        """, (
            registro["razao_social"],
            registro["municipio"],
            registro["uf"],
            registro["situacao_cadastral"],
            registro["data_abertura"],
            registro["atividade_economica"],
            registro["data_consulta"],
            cnpj
        ))

    else:

        conexao.execute("""
            INSERT INTO fornecedores (
                cnpj,
                razao_social,
                municipio,
                uf,
                situacao_cadastral,
                data_abertura,
                atividade_economica,
                ultima_consulta_sucesso
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            cnpj,
            registro["razao_social"],
            registro["municipio"],
            registro["uf"],
            registro["situacao_cadastral"],
            registro["data_abertura"],
            registro["atividade_economica"],
            registro["data_consulta"]
        ))


def salvar_processamento(conexao, registro):

    conexao.execute("""
        INSERT INTO processamentos (
            cnpj_original,
            cnpj_padronizado,
            categoria_informada,
            status_http,
            status_processamento,
            motivo_erro,
            data_consulta,
            tentativas
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        registro["cnpj_original"],
        registro["cnpj_padronizado"],
        registro["categoria_informada"],
        registro["status_http"],
        registro["status_processamento"],
        registro["motivo_erro"],
        registro["data_consulta"],
        registro["tentativas"]
    ))


def salvar_resultados(conexao, resultados):

    try:
        conexao.execute("DELETE FROM processamentos")

        for registro in resultados:
            salvar_fornecedor(conexao, registro)
            salvar_processamento(conexao, registro)

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise


if __name__ == "__main__":
    conexao = conectar_banco()
    criar_tabelas(conexao)
    conexao.close()

    print("Banco de dados criado com sucesso.")