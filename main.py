import discord
from discord import app_commands
from discord.ext import commands
import sqlite3

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

# Definir prefixo para o bot
bot = commands.Bot(command_prefix="/", intents=intents)
tree = bot.tree

def conectar():
    return sqlite3.connect("rpg_armazem.db")

# Checagem de cargo (slash command usa interaction)
def tem_cargo_autorizado(interaction: discord.Interaction, cargo_necessario="Guilda"):
    return any(role.name.lower() == cargo_necessario.lower() for role in interaction.user.roles)

# Evento de inicialização
@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user}")
    try:
        synced = await tree.sync()
        print(f"🌐 Slash commands sincronizados ({len(synced)} comandos)")
    except Exception as e:
        print(f"Erro ao sincronizar comandos: {e}")

# Comando para adicionar itens no banco
@tree.command(name="adicionar", description="Adiciona um item ao armazém (admin only)")
@app_commands.describe(tabela="Nome do baú", nome="Nome do item", quantidade="Quantidade", raridade="Raridade")
async def adicionar(interaction: discord.Interaction, tabela: str, nome: str, quantidade: int, raridade: str):
    if not tem_cargo_autorizado(interaction):
        await interaction.response.send_message("🚫 Você não tem permissão (cargo necessário: Guilda).", ephemeral=True)
        return

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(f"SELECT id, quantidade_atual, quantidade_total FROM {tabela} WHERE LOWER(nome) = LOWER(?)", (nome,))
    resultado = cursor.fetchone()

    if resultado:
        item_id, atual, total = resultado
        nova_atual = atual + quantidade
        novo_total = total + quantidade
        cursor.execute(f'''
            UPDATE {tabela}
            SET quantidade_atual = ?, quantidade_total = ?
            WHERE id = ?
        ''', (nova_atual, novo_total, item_id))
        await interaction.response.send_message(f"📦 Quantidade de **{nome}** atualizada: +{quantidade}. Total: {nova_atual}/{novo_total}")
    else:
        cursor.execute(f'''
            INSERT INTO {tabela}(nome, quantidade_atual, quantidade_total, raridade)
            VALUES (?, ?, ?, ?)
        ''', (nome, quantidade, quantidade, raridade))
        await interaction.response.send_message(f"✅ Item **{nome}** adicionado ao baú de {tabela} com quantidade {quantidade} e raridade {raridade}.")

    conn.commit()
    conn.close()

# Comando para remover itens do banco
@tree.command(name="remover", description="Remove um item do baú por ID (admin only)")
@app_commands.describe(tabela="Nome do baú", item_id="ID do item")
async def remover(interaction: discord.Interaction, tabela: str, item_id: int):
    if not tem_cargo_autorizado(interaction):
        await interaction.response.send_message("🚫 Você não tem permissão (cargo necessário: Guilda).", ephemeral=True)
        return

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(f"DELETE FROM {tabela} WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    await interaction.response.send_message(f"🗑️ Item com ID {item_id} removido do baú **{tabela}**.")

# Retirar vários itens de várias tabelas
@tree.command(name="retirar_varios", description="Retira quantidades de vários itens em diferentes baús")
@app_commands.describe(itens="Formato: baú;item;quantidade | baú2;item2;quantidade2")
async def retirar_varios(interaction: discord.Interaction, itens: str):
    linhas = itens.split('|')
    mensagens = []
    conn = conectar()
    cursor = conn.cursor()

    for linha in linhas:
        partes = linha.strip().split(';')
        if len(partes) != 3:
            mensagens.append(f"❌ Formato inválido: `{linha.strip()}`")
            continue

        tabela, nome, quantidade_str = partes
        tabela = tabela.strip()
        nome = nome.strip()

        try:
            quantidade = int(quantidade_str.strip())
        except ValueError:
            mensagens.append(f"❌ Quantidade inválida em: `{linha.strip()}`")
            continue

        if quantidade <= 0:
            mensagens.append(f"❌ Quantidade deve ser maior que zero em: `{linha.strip()}`")
            continue

        cursor.execute(f"SELECT id, quantidade_atual FROM {tabela} WHERE LOWER(nome) = LOWER(?)", (nome,))
        resultado = cursor.fetchone()

        if not resultado:
            mensagens.append(f"❌ Item **{nome}** não encontrado no baú **{tabela}**.")
            continue

        item_id, atual = resultado
        nova_atual = atual - quantidade

        if nova_atual < 0:
            nova_atual = 0  # Evita quantidade negativa

        cursor.execute(f'''
            UPDATE {tabela}
            SET quantidade_atual = ?
            WHERE id = ?
        ''', (nova_atual, item_id))
        conn.commit()

        mensagens.append(f"➖ Retirado **{quantidade}** **{nome}**. Novo total: `{nova_atual}`")

    conn.close()

    # Montar embed de resposta
    embed = discord.Embed(
        title="🔄 Resultado da Retirada Múltipla",
        color=discord.Color.red(),
        description="\n".join(mensagens)
    )

    await interaction.response.send_message(embed=embed, ephemeral=False)

# Devolver vários itens de várias tabelas
@tree.command(name="devolver_varios", description="Devolve quantidades de vários itens em vários baúss.")
@app_commands.describe(
    itens="Use o formato: baú;item;quantidade | baú2;item2;quantidade2 ..."
)
async def devolver_varios(interaction: discord.Interaction, itens: str):
    """
    Devolve (adiciona) quantidade de vários itens em diferentes tabelas.
    Formato: baú;item;quantidade | baú2;item2;quantidade2
    """
    conn = conectar()
    cursor = conn.cursor()

    lista_itens = itens.split("|")
    mensagens = []

    for item in lista_itens:
        try:
            tabela, nome, quantidade = item.strip().split(";")
            quantidade = int(quantidade)
        except ValueError:
            mensagens.append(f"❌ Formato inválido: `{item.strip()}`")
            continue

        cursor.execute(f"SELECT id, quantidade_atual, quantidade_total FROM {tabela} WHERE LOWER(nome) = LOWER(?)", (nome.strip().lower(),))
        resultado = cursor.fetchone()

        if not resultado:
            mensagens.append(f"❌ {nome} em {tabela} não encontrado.")
            continue

        item_id, atual, total = resultado
        nova_atual = atual + quantidade

        if nova_atual > total:
            nova_atual = total
            mensagens.append(f"⚠️ Atenão, o {nome} possuia menos do que foi devolvido. A quantidade de {nome} no baú {tabela} está limitado ao máximo de: `{nova_atual}`")
        else:
            mensagens.append(f"✅ Devolvido **{quantidade}** **{nome}** ao baú **{tabela}**. Agora: `{nova_atual}`")

        cursor.execute(f'''
            UPDATE {tabela}
            SET quantidade_atual = ?
            WHERE id = ?
        ''', (nova_atual, item_id))

    conn.commit()
    conn.close()

    # Criar Embed simplificado
    embed = discord.Embed(
        title="📦 Devolver Vários Itens",
        description="\n".join(mensagens),
        color=discord.Color.green()
    )

    await interaction.response.send_message(embed=embed, ephemeral=False)


# Comando para listar os itens da tabela
@tree.command(name="listar", description="Lista todos os itens de uma tabela")
@app_commands.describe(tabela="Nome da tabela")
async def listar(interaction: discord.Interaction, tabela: str):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {tabela}")
    itens = cursor.fetchall()
    conn.close()

    if not itens:
        await interaction.response.send_message(f"Nenhum item encontrado em {tabela}.", ephemeral=True)
        return

    embed = discord.Embed(
        title=f"📦 Itens em {tabela}",
        color=discord.Color.blurple()
    )

    for item in itens:
        nome = item[1]
        quantidade = f"{item[2]}/{item[3]}"
        raridade = item[4]
        embed.add_field(
            name=f"🆔 {item[0]} - {nome}",
            value=f"Quantidade: `{quantidade}`\nRaridade: `{raridade}`",
            inline=False
        )

    await interaction.response.send_message(embed=embed, ephemeral=True)

# Comando para lsitar os itens por raridade
@tree.command(name="por_raridade", description="Lista itens filtrando pela raridade")
@app_commands.describe(tabela="Nome da tabela", raridade="Raridade desejada")
async def por_raridade(interaction: discord.Interaction, tabela: str, raridade: str):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {tabela} WHERE raridade = ?", (raridade,))
    itens = cursor.fetchall()
    conn.close()

    if not itens:
        await interaction.response.send_message(f"Nenhum item com raridade '{raridade}' em {tabela}.", ephemeral=True)
        return

    embed = discord.Embed(
        title=f"🔎 Itens em {tabela} com raridade '{raridade}'",
        color=discord.Color.green()
    )

    for item in itens:
        embed.add_field(
            name=f"🆔 {item[0]} - {item[1]}",
            value=f"Quantidade: `{item[2]}/{item[3]}`",
            inline=False
        )

    await interaction.response.send_message(embed=embed, ephemeral=True)

# Comando para gastar um item. Pensado nas poções e rações.
@tree.command(name="gastar", description="Gasta uma quantidade do total de um item.")
@app_commands.describe(
    tabela="Nome da tabela",
    nome="Nome do item",
    quantidade="Quantidade a gastar do total"
)
async def gastar(interaction: discord.Interaction, tabela: str, nome: str, quantidade: int):
    """
    Retira uma quantidade do TOTAL de um item (quantidade_total).
    Não altera a quantidade atual. Só executa se quantidade_atual <= quantidade_total.
    """
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute(f"SELECT id, quantidade_atual, quantidade_total FROM {tabela} WHERE LOWER(nome) = LOWER(?)", (nome.lower(),))
    resultado = cursor.fetchone()

    if not resultado:
        await interaction.response.send_message(
            f"❌ Item **{nome}** não encontrado na tabela **{tabela}**.",
            ephemeral=True
        )
        conn.close()
        return

    item_id, atual, total = resultado

    if atual > total:
        await interaction.response.send_message(
            f"❌ Operação bloqueada. A quantidade atual (**{atual}**) está maior que o total (**{total}**). Ajuste antes de gastar.",
            ephemeral=True
        )
        conn.close()
        return

    if quantidade > total:
        await interaction.response.send_message(
            f"❌ Não é possível gastar {quantidade}. O total disponível é {total}.",
            ephemeral=True
        )
        conn.close()
        return

    novo_total = total - quantidade

    cursor.execute(f'''
        UPDATE {tabela}
        SET quantidade_total = ?
        WHERE id = ?
    ''', (novo_total, item_id))

    conn.commit()
    conn.close()

    embed = discord.Embed(
        title="🛠️ Gastar Item",
        description=(
            f"**{nome}** em **{tabela}**\n"
            f"➖ {quantidade} do total\n"
            f"Novo total: {novo_total}\n"
            f"Quantidade atual permanece: {atual}"
        ),
        color=discord.Color.red()
    )

    await interaction.response.send_message(embed=embed, ephemeral=False)

# Comando help
@tree.command(name="help", description="Exibe a lista de comandos e baús disponíveis")
async def help_command(interaction: discord.Interaction):
    # 🔒 Defina aqui as tabelas que não devem aparecer na listagem
    tabelas_ocultas = ["sqlite_sequence"]  # ← Coloque aqui o nome da(s) tabela(s) que quer ocultar

    # 📂 Buscar tabelas no banco
    conn = conectar()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tabelas = cursor.fetchall()

        # 🔍 Filtrar tabelas que não estão na lista de ocultação
        tabelas_visiveis = [t[0] for t in tabelas if t[0] not in tabelas_ocultas]

        lista_tabelas = ", ".join(tabelas_visiveis) if tabelas_visiveis else "Nenhum baú encontrada."
    except Exception as e:
        lista_tabelas = "Erro ao buscar baús."
        print(f"Erro ao buscar baús: {e}")

    conn.close()

    # 📝 Criar o embed
    embed = discord.Embed(
        title="📘 Lista de Comandos e baús(tabelas):",
        description="Aqui estão os comandos disponíveis no bot:",
        color=discord.Color.blue()
    )

    embed.add_field(
        name="/adicionar",
        value="Adiciona um item a um baú. (Requer cargo **Guilda**)",
        inline=False
    )
    embed.add_field(
        name="/remover",
        value="Remove um item do baú pelo ID. (Requer cargo **Guilda**)",
        inline=False
    )
    embed.add_field(
        name="/retirar_varios",
        value="Retira quantidade de **vários itens** de uma vez.\n"
              "🔹 Sintaxe: `baú;item;quantidade | baú2;item2;quantidade2`",
        inline=False
    )
    embed.add_field(
        name="/devolver_varios",
        value="Devolve quantidade de **vários itens** de uma vez.\n"
              "🔹 Sintaxe: `baú;item;quantidade | baú2;item2;quantidade2`",
        inline=False
    )
    embed.add_field(
        name="/gastar",
        value="Remover em definitivo o item do armazém. (gasto ou comprado).",
        inline=False
    )
    embed.add_field(
        name="/listar",
        value="Lista todos os itens de um baú (privado).",
        inline=False
    )
    embed.add_field(
        name="/por_raridade",
        value="Lista itens de um baú filtrando pela raridade (privado).",
        inline=False
    )
    embed.add_field(
        name="📂 Baús disponíveis no armazém:",
        value=lista_tabelas,
        inline=False
    )

    # 📤 Enviar embed de forma privada
    await interaction.response.send_message(embed=embed, ephemeral=True)

# Substitua 'SEU_TOKEN_AQUI' pelo token real do bot
bot.run("SEU_TOKEN_AQUI")