import os
import discord
from discord import app_commands, ui
from dotenv import load_dotenv
import database as db

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID"))

class MimicFAQBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        db.init_db()
        MY_GUILD = discord.Object(id=GUILD_ID)
        self.tree.copy_global_to(guild=MY_GUILD)
        await self.tree.sync(guild=MY_GUILD)
        print("✅ Comandi sincronizzati!")

    async def on_ready(self):
        print(f"🤖 {self.user} online!")

client = MimicFAQBot()

# ====================== COMANDI PUBBLICI ======================

@client.tree.command(name="faq", description="Mostra una FAQ")
async def faq_cmd(interaction: discord.Interaction, chiave: str):
    row = db.get_faq(interaction.guild_id, chiave)
    if not row:
        return await interaction.response.send_message("❌ FAQ non trovata.", ephemeral=True)

    db.incrementa_utilizzi(interaction.guild_id, chiave)

    embed = discord.Embed(
        title=f"📚 {row['titolo']}",
        description=f"─────────────────────────────\n{row['risposta']}",
        color=discord.Color.blue()
    )
    embed.add_field(name="Categoria", value=row["categoria"], inline=True)
    embed.add_field(name="Tag", value=row["tag"] or "—", inline=True)
    embed.add_field(name="Utilizzi", value=str(row["utilizzi"] + 1), inline=True)
    embed.set_footer(text=f"Chiave: {row['chiave']}")
    await interaction.response.send_message(embed=embed)


@client.tree.command(name="faq_lista", description="Lista di tutte le FAQ di questo server")
async def faq_lista(interaction: discord.Interaction):
    rows = db.get_tutte_faq(interaction.guild_id)
    if not rows:
        return await interaction.response.send_message("📭 Nessuna FAQ su questo server.", ephemeral=True)

    embed = discord.Embed(title=f"📋 FAQ di {interaction.guild.name}", color=discord.Color.gold())
    categorie = {}
    for r in rows:
        cat = r["categoria"]
        categorie.setdefault(cat, []).append(r)

    for cat, faqs in categorie.items():
        testo = "\n".join([f"`{f['chiave']}` → {f['titolo']}" for f in faqs])
        embed.add_field(name=f"📁 {cat.upper()}", value=testo, inline=False)

    await interaction.response.send_message(embed=embed)


@client.tree.command(name="faq_cerca", description="Cerca FAQ per parola")
async def faq_cerca(interaction: discord.Interaction, parola: str):
    rows = db.cerca_faq(interaction.guild_id, parola)
    if not rows:
        return await interaction.response.send_message(
            f"❌ Nessun risultato per `{parola}`.",
            ephemeral=True
        )

    embed = discord.Embed(title=f"🔎 Risultati per: {parola}", color=discord.Color.teal())
    for r in rows:
        embed.add_field(
            name=f"`{r['chiave']}` — {r['titolo']}",
            value=r['risposta'][:100] + "..." if len(r['risposta']) > 100 else r['risposta'],
            inline=False
        )
    await interaction.response.send_message(embed=embed)


# ====================== COMANDI STAFF ======================

@client.tree.command(name="faq_aggiungi", description="Aggiungi una nuova FAQ (richiede Manage Server)")
@app_commands.checks.has_permissions(manage_guild=True)
async def faq_aggiungi(interaction: discord.Interaction):
    class ModalAggiungi(ui.Modal, title="➕ Nuova FAQ"):
        chiave = ui.TextInput(
            label="Chiave",
            placeholder="es: srd-italiano",
            required=True
        )
        titolo = ui.TextInput(
            label="Titolo",
            required=True
        )
        risposta = ui.TextInput(
            label="Risposta",
            style=discord.TextStyle.paragraph,
            required=True
        )
        categoria = ui.TextInput(
            label="Categoria",
            default="generale",
            required=True
        )
        tag = ui.TextInput(
            label="Tag (separati da virgola)",
            required=False
        )

        async def on_submit(self, interaction: discord.Interaction):
            success = db.aggiungi_faq(
                interaction.guild_id,
                str(self.chiave),
                str(self.titolo),
                str(self.risposta),
                str(self.categoria),
                str(self.tag),
                interaction.user.id
            )
            if success:
                await interaction.response.send_message(
                    f"✅ FAQ `{self.chiave}` aggiunta!",
                    ephemeral=True
                )
            else:
                await interaction.response.send_message(
                    f"❌ La chiave `{self.chiave}` esiste già.",
                    ephemeral=True
                )

    await interaction.response.send_modal(ModalAggiungi())


@client.tree.command(name="faq_modifica", description="Modifica una FAQ esistente (richiede Manage Server)")
@app_commands.checks.has_permissions(manage_guild=True)
async def faq_modifica(interaction: discord.Interaction, chiave: str):
    row = db.get_faq(interaction.guild_id, chiave)
    if not row:
        return await interaction.response.send_message("❌ FAQ non trovata.", ephemeral=True)

    class ModalModifica(ui.Modal, title="✏️ Modifica FAQ"):
        titolo = ui.TextInput(
            label="Titolo",
            default=row["titolo"]
        )
        risposta = ui.TextInput(
            label="Risposta",
            style=discord.TextStyle.paragraph,
            default=row["risposta"]
        )
        categoria = ui.TextInput(
            label="Categoria",
            default=row["categoria"]
        )
        tag = ui.TextInput(
            label="Tag",
            default=row["tag"] or "",
            required=False
        )

        async def on_submit(self, interaction: discord.Interaction):
            success = db.modifica_faq(
                interaction.guild_id,
                chiave,
                str(self.titolo),
                str(self.risposta),
                str(self.categoria),
                str(self.tag)
            )
            if success:
                await interaction.response.send_message(
                    f"✅ FAQ `{chiave}` aggiornata!",
                    ephemeral=True
                )
            else:
                await interaction.response.send_message(
                    "❌ Errore durante la modifica.",
                    ephemeral=True
                )

    await interaction.response.send_modal(ModalModifica())


@client.tree.command(name="faq_elimina", description="Elimina una FAQ (richiede Manage Server)")
@app_commands.checks.has_permissions(manage_guild=True)
async def faq_elimina(interaction: discord.Interaction, chiave: str):
    row = db.get_faq(interaction.guild_id, chiave)
    if not row:
        return await interaction.response.send_message("❌ FAQ non trovata.", ephemeral=True)

    class ConfirmView(ui.View):
        def __init__(self):
            super().__init__(timeout=30)

        @ui.button(label="✅ Elimina", style=discord.ButtonStyle.danger)
        async def confirm(self, interaction2: discord.Interaction, button: ui.Button):
            if db.elimina_faq(interaction.guild_id, chiave):
                await interaction2.response.edit_message(
                    content=f"🗑️ FAQ `{chiave}` eliminata definitivamente.",
                    view=None
                )
            else:
                await interaction2.response.edit_message(
                    content="❌ Errore durante l'eliminazione.",
                    view=None
                )

        @ui.button(label="❌ Annulla", style=discord.ButtonStyle.gray)
        async def cancel(self, interaction2: discord.Interaction, button: ui.Button):
            await interaction2.response.edit_message(
                content="Operazione annullata.",
                view=None
            )

    embed = discord.Embed(
        title="⚠️ Conferma eliminazione",
        description=f"Stai per eliminare la FAQ:\n**{row['titolo']}** (`{chiave}`)\n\nSei sicuro?",
        color=discord.Color.red()
    )
    await interaction.response.send_message(embed=embed, view=ConfirmView(), ephemeral=True)


# ====================== AVVIO ======================

if __name__ == "__main__":
    client.run(TOKEN)