from google.cloud import firestore
from google.oauth2 import service_account # Importação necessária

# --- Configuração ---
# IMPORTANTE: Substitua com os seus dados.
PROJECT_ID = 'teste-468819'

DATABASE = 'testedb'
# Coloque o caminho completo para o seu arquivo de chave JSON.
PATH_TO_KEY_FILE = 'C:/Users/Matheus Monte/Documents/Firestore/teste-468819-3c3d4410b181.json'


# --- Conexão usando o arquivo JSON ---
# Cria um objeto de credenciais a partir do caminho do arquivo.
credentials = service_account.Credentials.from_service_account_file(PATH_TO_KEY_FILE)

# Passa as credenciais explicitamente ao criar o cliente do Firestore.
# O script agora IGNORA a autenticação do ambiente (gcloud auth).
db = firestore.Client(project=PROJECT_ID, database=DATABASE, credentials=credentials)

print(f"Conectado ao projeto '{PROJECT_ID}' usando o arquivo de chave.")
print("-" * 40)


# --- 1. OPERAÇÃO DE CRIAÇÃO (CREATE) ---
# print("1. CRIANDO um novo documento...")
# doc_ref = db.collection('usuarios').document()
# doc_ref.set({
#     'primeiro_nome': 'Claude',
#     'ultimo_nome': 'Shannon',
#     'ano_nascimento': 1916
# })
# id_do_documento = doc_ref.id
# print(f" -> Documento criado com o ID: {id_do_documento}")


# --- 2. OPERAÇÃO DE ATUALIZAÇÃO (UPDATE) ---
# print(f"\n2. ATUALIZANDO o documento com ID {id_do_documento}...")
# documento_para_atualizar = db.collection('usuarios').document(id_do_documento)
# documento_para_atualizar.update({
#     'apelido': 'Pai da Computação',
#     'status': 'ativo'
# })
# print(" -> Documento atualizado com sucesso.")


# --- 3. OPERAÇÃO DE LEITURA (READ) ---
print("\n3. LENDO todos os documentos da coleção...")
usuarios_ref = db.collection('usuarios')
docs = usuarios_ref.stream()
for doc in docs:
    print(f'   {doc.id} => {doc.to_dict()}')


# # --- 4. OPERAÇÃO DE EXCLUSÃO (DELETE) ---
# id_do_documento =  'uxTca185faVqkHro88jg'
# print(f"\n4. EXCLUINDO o documento com ID {id_do_documento}...")
# db.collection('usuarios').document(id_do_documento).delete()
# print(" -> Documento excluído com sucesso.")


# --- Verificação Final ---
# print("\n5. VERIFICANDO a coleção após a exclusão...")
# docs_depois_deletar = db.collection('usuarios').stream()
# if not list(docs_depois_deletar):
#     print(" -> A coleção não contém mais o documento criado. Sucesso!")
# else:
#     print(" -> Documentos restantes:")
#     # Recria o iterador, pois ele foi consumido no `list()`
#     docs_restantes = db.collection('usuarios').stream() 
#     for doc in docs_restantes:
#          print(f'   {doc.id} => {doc.to_dict()}')

# print("-" * 40)
print("Script concluído.")