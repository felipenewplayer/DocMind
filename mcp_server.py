import os
from mcp.server import MCPServer
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Na v2.3.0, inicializamos apenas com o nome do servidor
mcp = MCPServer("DocMind-MCP")

# Configurações alinhadas com o seu DocMind
CHROMA_PATH = "./data/vectordb"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
vector_db = Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)


@mcp.tool()
def pesquisar_documentos(pergunta: str, top_k: int = 4) -> str:
    """
    Pesquisa na base de conhecimento do DocMind (arquivos PDF, TXT e XLSX).
    Retorna os trechos mais relevantes junto com o nome exato do documento fonte.
    Use esta ferramenta sempre que precisar de dados de relatórios, planilhas ou documentos internos.
    """
    resultados = vector_db.similarity_search(pergunta, k=top_k)

    if not resultados:
        return "Nenhuma informação relevante encontrada nos documentos carregados no DocMind."

    blocos_formatados = []
    for doc in resultados:
        fonte = os.path.basename(doc.metadata.get("source", "Fonte desconhecida"))
        pagina = doc.metadata.get("page", "")
        info_pagina = f" (Página {pagina + 1})" if isinstance(pagina, int) else ""

        blocos_formatados.append(
            f"[Fonte: {fonte}{info_pagina}]\n{doc.page_content}"
        )

    return "\n\n---\n\n".join(blocos_formatados)


@mcp.tool()
def listar_documentos_disponiveis() -> str:
    """
    Lista todos os documentos atualmente indexados no banco vetorial do DocMind.
    Útil para o agente saber quais arquivos existem antes de fazer uma busca específica.
    """
    dados = vector_db.get()
    metadados = dados.get("metadatas", [])

    fontes = sorted(list({
        os.path.basename(m["source"])
        for m in metadados if m and "source" in m
    }))

    if not fontes:
        return "Nenhum documento encontrado no banco vetorial."

    return "Documentos disponíveis na base:\n- " + "\n- ".join(fontes)


if __name__ == "__main__":
    print("🚀 Iniciando DocMind MCP Server via Streamable HTTP...")
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)

