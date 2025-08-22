

-----

# Estrutura do Banco de Dados Firestore para Chatbot Multi-Tenant

Este documento descreve a arquitetura de dados no Google Firestore projetada para suportar um chatbot com histórico de conversas para múltiplos clientes (multi-tenant). A estrutura garante isolamento de dados, escalabilidade e performance.

## 1\. Visão Geral e Diagrama da Estrutura

A arquitetura se baseia em subcoleções aninhadas para particionar os dados de forma lógica e segura. A chave primária para qualquer registro de usuário é a combinação de um `clientId` (identificador do cliente) e um `userId` (identificador do usuário dentro daquele cliente).

```
[COLEÇÃO] clients
    │
    └── [DOCUMENTO] {clientId}
    |   ├── clientName: "Nome do Cliente"
    |   │
    |   └── [SUBCOLEÇÃO] users
    |       │
    |       └── [DOCUMENTO] {userId}
    |           ├── displayName: "Nome do Usuário"
    |           │
    |           └── [SUBCOLEÇÃO] conversations
    |               │
    |               └── [DOCUMENTO] {conversationId}
    |                   ├── title: "Título da Conversa"
    |                   ├── createdAt: Timestamp
    |                   ├── updatedAt: Timestamp
    |                   │
    |                   └── [SUBCOLEÇÃO] messages
    |                       │
    |                       └── [DOCUMENTO] {messageId}
    |                           ├── role: "user" | "bot"
    |                           ├── timestamp: Timestamp
    |                           └── content: { text: "...", sqlQuery: "..." }
    |
    └── ... (outros clientes)
```

## 2\. Detalhamento das Coleções

### 2.1. Coleção `clients`

Coleção raiz que isola os dados por cliente.

  * **Caminho:** `clients`
  * **Documento:** `{clientId}` (ID único em string para o cliente, ex: `empresa_xpto`)
  * **Campos:**
    | Campo | Tipo | Descrição |
    | :--- | :--- | :--- |
    | `clientName` | `string` | Nome comercial do cliente. |
    | `subscriptionTier`| `string` | (Opcional) Plano de assinatura. |
    | `createdAt` | `timestamp`| Data de criação do registro do cliente. |

### 2.2. Subcoleção `users`

Armazena os usuários pertencentes a um cliente específico.

  * **Caminho:** `clients/{clientId}/users`
  * **Documento:** `{userId}` (ID do usuário, como string. Ex: `"789"`)
  * **Campos:**
    | Campo | Tipo | Descrição |
    | :--- | :--- | :--- |
    | `displayName` | `string` | Nome de exibição do usuário. |
    | `email` | `string` | Email de contato do usuário. |

### 2.3. Subcoleção `conversations`

Cada documento representa uma conversa única de um usuário.

  * **Caminho:** `clients/{clientId}/users/{userId}/conversations`
  * **Documento:** `{conversationId}` (ID único gerado pelo Firestore)
  * **Campos:**
    | Campo | Tipo | Descrição |
    | :--- | :--- | :--- |
    | `title` | `string` | Título da conversa, para fácil identificação. |
    | `createdAt` | `timestamp`| Data da primeira mensagem. |
    | `updatedAt` | `timestamp`| Data da última mensagem (útil para ordenação). |

### 2.4. Subcoleção `messages`

Cada documento é uma mensagem trocada dentro de uma conversa.

  * **Caminho:** `clients/{clientId}/users/{userId}/conversations/{conversationId}/messages`
  * **Documento:** `{messageId}` (ID único gerado pelo Firestore)
  * **Campos:**
    | Campo | Tipo | Descrição |
    | :--- | :--- | :--- |
    | `role` | `string` | Quem enviou: `"user"` ou `"bot"`. |
    | `timestamp` | `timestamp`| Data exata do envio (essencial para ordenar o chat). |
    | `content` | `map` | Objeto contendo o corpo da mensagem. |
    | `content.text` | `string` | O texto da mensagem em linguagem natural. |
    | `content.sqlQuery` | `string` | (Opcional) A consulta SQL gerada pelo bot. |

## 3\. Exemplo de Dados Detalhado

Abaixo está um exemplo da estrutura para um cliente `empresa_xpto`, com um usuário `Juliana` (`userId: "789"`) que possui duas conversas distintas.

```json
{
  "clients": {
    "empresa_xpto": {
      "clientName": "Empresa XPTO Soluções",
      "users": {
        "789": {
          "displayName": "Juliana Rios",
          "email": "juliana.rios@xpto.com",
          "conversations": {
            "conv_A1B2": {
              "title": "Análise de Faturamento Mensal",
              "createdAt": "2025-08-22T09:30:00Z",
              "updatedAt": "2025-08-22T09:30:45Z",
              "messages": {
                "msg_001": {
                  "role": "user",
                  "timestamp": "2025-08-22T09:30:00Z",
                  "content": {
                    "text": "Qual foi o faturamento total no mês de julho de 2025?"
                  }
                },
                "msg_002": {
                  "role": "bot",
                  "timestamp": "2025-08-22T09:30:45Z",
                  "content": {
                    "text": "O faturamento total em julho de 2025 foi de R$ 315.480,22. A consulta SQL utilizada para obter este valor foi:",
                    "sqlQuery": "SELECT SUM(valor_total) FROM pedidos WHERE EXTRACT(MONTH FROM data_pedido) = 7 AND EXTRACT(YEAR FROM data_pedido) = 2025;"
                  }
                }
              }
            },
            "conv_C3D4": {
              "title": "Status de Projetos",
              "createdAt": "2025-08-22T09:45:10Z",
              "updatedAt": "2025-08-22T09:46:05Z",
              "messages": {
                "msg_101": {
                  "role": "user",
                  "timestamp": "2025-08-22T09:45:10Z",
                  "content": {
                    "text": "O projeto 'Orion' está no prazo?"
                  }
                },
                "msg_102": {
                  "role": "bot",
                  "timestamp": "2025-08-22T09:45:50Z",
                  "content": {
                    "text": "Sim, o projeto 'Orion' está com 90% de suas tarefas concluídas e a previsão de entrega permanece a mesma."
                  }
                },
                "msg_103": {
                  "role": "user",
                  "timestamp": "2025-08-22T09:46:05Z",
                  "content": {
                    "text": "Ótimo, obrigada pela informação!"
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
```

## 4\. Exemplo de Código (JavaScript / Node.js)

Este exemplo de código usa o SDK `firebase-admin` para interagir com a estrutura definida.

```javascript
// Importe o necessário (ex: em um ambiente Node.js)
const { initializeApp, cert } = require('firebase-admin/app');
const { getFirestore, Timestamp } = require('firebase-admin/firestore');

// Inicialize o SDK com suas credenciais
const serviceAccount = require('./path/to/your/serviceAccountKey.json');
initializeApp({
  credential: cert(serviceAccount)
});

const db = getFirestore();

/**
 * Adiciona uma nova mensagem a uma conversa existente.
 * @param {string} clientId - ID do cliente (ex: 'empresa_xpto')
 * @param {string} userId - ID do usuário (ex: '789')
 * @param {string} conversationId - ID da conversa (ex: 'conv_A1B2')
 * @param {'user' | 'bot'} role - Quem está enviando a mensagem.
 * @param {object} content - O conteúdo da mensagem (ex: { text: 'Olá' })
 */
async function adicionarMensagem(clientId, userId, conversationId, role, content) {
  const conversationRef = db.collection('clients').doc(clientId)
                            .collection('users').doc(userId)
                            .collection('conversations').doc(conversationId);

  const messagesRef = conversationRef.collection('messages');
  
  const now = Timestamp.now();

  // 1. Adiciona a nova mensagem
  await messagesRef.add({
    role: role,
    content: content,
    timestamp: now
  });

  // 2. Atualiza o campo 'updatedAt' da conversa para refletir a nova atividade
  await conversationRef.update({
    updatedAt: now
  });
  
  console.log('Mensagem adicionada e conversa atualizada com sucesso!');
}


/**
 * Busca e exibe todas as mensagens de uma conversa específica.
 * @param {string} clientId - ID do cliente
 * @param {string} userId - ID do usuário
 * @param {string} conversationId - ID da conversa
 */
async function buscarMensagens(clientId, userId, conversationId) {
  const messagesRef = db.collection('clients').doc(clientId)
                        .collection('users').doc(userId)
                        .collection('conversations').doc(conversationId)
                        .collection('messages')
                        .orderBy('timestamp', 'asc'); // Ordena pela mais antiga

  const snapshot = await messagesRef.get();
  
  if (snapshot.empty) {
    console.log('Nenhuma mensagem encontrada nesta conversa.');
    return;
  }
  
  console.log(`--- Mensagens da Conversa: ${conversationId} ---`);
  snapshot.forEach(doc => {
    const data = doc.data();
    console.log(`[${data.role.toUpperCase()}] ${data.content.text}`);
    if (data.content.sqlQuery) {
        console.log(`   SQL: ${data.content.sqlQuery}`);
    }
  });
  console.log('-------------------------------------------');
}

// --- Exemplo de uso ---
async function main() {
    const CLIENT_ID = 'empresa_xpto';
    const USER_ID = '789';
    const CONVERSATION_ID = 'conv_A1B2';

    // Buscando as mensagens da primeira conversa
    await buscarMensagens(CLIENT_ID, USER_ID, CONVERSATION_ID);

    // Adicionando uma nova mensagem a essa conversa
    await adicionarMensagem(
        CLIENT_ID, 
        USER_ID, 
        CONVERSATION_ID, 
        'user', 
        { text: 'Pode detalhar por categoria de produto?' }
    );
}

main();
```

## 5\. Principais Vantagens

  - **Isolamento de Dados**: A estrutura impede que dados de um cliente vazem para outro.
  - **Segurança**: Facilita a criação de regras de segurança no Firestore para que um usuário só acesse os dados do seu próprio `clientId`.
  - **Performance**: As consultas são eficientes, pois operam em subconjuntos de dados menores e bem definidos.
  - **Escalabilidade**: Adicionar novos clientes, usuários ou mensagens não degrada a performance para os demais.