🏰 RPG Armazém Bot (Discord)

Bot para gerenciamento de armazém de itens de RPG no Discord, utilizando Slash Commands e banco de dados SQLite.

Permite controlar baús (tabelas), adicionar, remover, listar e movimentar itens de forma organizada dentro do servidor.

🚀 Tecnologias Utilizadas

🐍 Python 3.10+

🤖 Discord.py
 2.x

🗄 SQLite3

🌐 Slash Commands (app_commands)

Dependências definidas em requirements.txt 

requirements

.

📂 Estrutura do Projeto<br>
📦 rpg-armazem-bot<br>
 ┣ 📜 main.py              # Arquivo principal do bot<br>
 ┣ 📜 rpg_armazem.py       # Script de criação do banco de dados<br>
 ┣ 📜 rpg_armazem.db       # Banco SQLite<br>
 ┣ 📜 requirements.txt     # Dependências<br>
 ┗ 📜 discloud.config      # Config para deploy (Discloud)<br>
🗄 Estrutura do Banco de Dados<br>

O banco rpg_armazem.db é criado automaticamente pelo script rpg_armazem.py <br>

rpg_armazem<br>

.

Cada baú é uma tabela independente contendo:

Campo	Tipo	Descrição<br>
id	INTEGER	ID único do item<br>
nome	TEXT	Nome do item<br>
quantidade_atual	INTEGER	Quantidade disponível<br>
quantidade_total	INTEGER	Quantidade total registrada<br>
raridade	TEXT	Raridade do item<br>
📦 Baús padrão criados:<br>

armas

armaduras

itens

poções

consumiveis

espolios

mapas

⚙️ Como Instalar<br>
1️⃣ Clonar o repositório <br>
git clone https://github.com/Rodrigodvb/bot-de-armazem-para-jogo-de-rpg<br>
cd rpg-armazem-bot<br>
2️⃣ Criar ambiente virtual (opcional, mas recomendado)<br>
python -m venv venv<br>
source venv/bin/activate  # Linux/Mac<br>
venv\Scripts\activate     # Windows<br>
3️⃣ Instalar dependências<br>
pip install -r requirements.txt<br>
4️⃣ Configurar o Token<br>

No arquivo main.py, substitua:<br>

bot.run("SEU_TOKEN_AQUI")<br>

Pelo token real do seu bot do Discord.

🔐 Permissões

Alguns comandos exigem que o usuário possua o cargo:

Guilda

Caso não possua, o bot bloqueará a ação.

📘 Lista de Comandos

Todos os comandos utilizam Slash Commands (/).

➕ /adicionar

Adiciona um item ao baú.
🔒 Requer cargo Guilda

Parâmetros:

tabela

nome

quantidade

raridade

🗑 /remover

Remove um item pelo ID.
🔒 Requer cargo Guilda

Parâmetros:

tabela

item_id

➖ /retirar_varios

Retira múltiplos itens de vários baús.

Formato:

baú;item;quantidade | baú2;item2;quantidade2

Exemplo:

armas;Espada Longa;2 | poções;Poção de Cura;3<br>
➕ /devolver_varios

Devolve múltiplos itens para vários baús.

Formato:

baú;item;quantidade | baú2;item2;quantidade2<br>
📋 /listar

Lista todos os itens de um baú (resposta privada).

Parâmetro:

tabela

🔎 /por_raridade

Lista itens filtrando por raridade (resposta privada).

Parâmetros:

tabela

raridade

🛠 /gastar

Remove permanentemente do total do item (uso definitivo).

Parâmetros:

tabela

nome

quantidade

📘 /help

Exibe:

Lista de comandos

Baús disponíveis no banco

🧠 Lógica de Funcionamento

O sistema trabalha com dois valores importantes:

quantidade_atual → Quantidade disponível no momento.

quantidade_total → Total registrado no armazém.

Isso permite:

Emprestar/retirar itens temporariamente.

Gastar itens definitivamente.

Controlar devoluções corretamente.

🌐 Deploy

O projeto já contém um arquivo discloud.config, facilitando deploy na Discloud.

Basta enviar os arquivos e configurar o token como variável de ambiente (recomendado).

🔮 Possíveis Melhorias Futuras

✅ Sistema de logs

✅ Sistema de permissões por múltiplos cargos

✅ Paginação automática nos embeds

✅ Proteção contra SQL Injection (uso de whitelist de tabelas)

✅ Interface web para gerenciamento

✅ Sistema de backup automático do banco
